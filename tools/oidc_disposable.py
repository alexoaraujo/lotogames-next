"""Disposable HTTPS discovery/JWKS fixture for CI; not a production identity provider.
No user database, login, token endpoint or refresh flow. Keys and access tokens are
created solely in a temporary directory/process, bound to loopback, then discarded.
"""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse, base64, json, os, ssl, subprocess, tempfile, threading, time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
AUDIENCE = 'lotogames-ci-synthetic'
ADMIN = 'demo-admin-subject'
AUDITOR = 'demo-auditor-subject'
KID = 'disposable-ci-key'

def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('ascii')

def compact(value):
    return b64(json.dumps(value, separators=(',', ':')).encode())

def openssl(*args, data=None):
    return subprocess.run(['openssl', *map(str, args)], input=data, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=True, timeout=25).stdout

class Issuer:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.ca = self.directory / 'ca.pem'
        ca_key = self.directory / 'ca.key'
        cert, tls_key, csr, ext = (self.directory / n for n in ('tls.pem', 'tls.key', 'tls.csr', 'tls.ext'))
        self.key = self.directory / 'sign.key'
        openssl('req','-x509','-newkey','rsa:2048','-nodes','-keyout',ca_key,'-out',self.ca,'-days','1','-subj','/CN=LotoGames disposable CI CA','-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign,cRLSign')
        openssl('req','-new','-newkey','rsa:2048','-nodes','-keyout',tls_key,'-out',csr,'-subj','/CN=localhost')
        ext.write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\n')
        openssl('x509','-req','-in',csr,'-CA',self.ca,'-CAkey',ca_key,'-CAcreateserial','-days','1','-extfile',ext,'-out',cert)
        openssl('genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',self.key)
        self.public_key = self.directory / 'sign.pub'
        self.public_key.write_bytes(openssl('pkey','-in',self.key,'-pubout'))
        mod = openssl('rsa','-in',self.key,'-noout','-modulus').decode().strip().split('=',1)[1]
        self.jwks = {'keys':[{'kty':'RSA','use':'sig','alg':'RS256','kid':KID,'n':b64(bytes.fromhex(mod)),'e':'AQAB'}]}
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args): pass
            def do_GET(self):
                if self.path == '/.well-known/openid-configuration':
                    value = {'issuer':owner.url,'jwks_uri':owner.url+'/jwks','id_token_signing_alg_values_supported':['RS256'],'response_types_supported':['code'],'subject_types_supported':['public']}
                elif self.path == '/jwks': value = owner.jwks
                else: self.send_error(404); return
                body = json.dumps(value).encode()
                self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
        self.server = ThreadingHTTPServer(('127.0.0.1',0), Handler)
        self.url = 'https://127.0.0.1:'+str(self.server.server_port)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert,tls_key)
        self.server.socket = context.wrap_socket(self.server.socket,server_side=True)
        self.thread = threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
    def close(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(timeout=5)
    def token(self,subject,typ='at+jwt',**overrides):
        now=int(time.time())
        claims={'iss':self.url,'aud':AUDIENCE,'sub':subject,'iat':now,'nbf':now-5,'exp':now+300}
        claims.update(overrides)
        message=compact({'alg':'RS256','kid':KID,'typ':typ})+'.'+compact(claims)
        signature=openssl('dgst','-sha256','-sign',self.key,data=message.encode())
        return message+'.'+b64(signature)

@contextmanager
def disposable_issuer():
    with tempfile.TemporaryDirectory(prefix='loto-oidc-') as temp:
        issuer=Issuer(temp)
        try: yield issuer
        finally: issuer.close()

def run_api():
    """Execute acceptance only against the fresh CI PostgreSQL service."""
    from oidc_smoke import request, check, ALLOWED, DENIED
    if os.environ.get('LOTO_OIDC_CI_CONFIRM') != 'disposable-synthetic-only':
        raise SystemExit('Explicit disposable laboratory confirmation required')
    # Never inherit or use Neon credentials for a write-capable CI API.
    env={k:v for k,v in os.environ.items() if not k.startswith(('LOTO_OIDC_','LOTO_LAB_','LOTO_NEON_','LOTO_OTLP_'))}
    env['LOTO_LAB_DB']='Host=127.0.0.1;Database=loto_audit;Username=loto_lab;Password=lab_ci_disposable'
    with disposable_issuer() as issuer:
        env.update(LOTO_OIDC_AUTHORITY=issuer.url,LOTO_OIDC_ISSUER=issuer.url,LOTO_OIDC_AUDIENCE=AUDIENCE,
                   LOTO_OIDC_ADMIN_SUB=ADMIN,LOTO_OIDC_AUDITOR_SUB=AUDITOR)
        # Linux .NET uses the OpenSSL trust configuration. Preserve system trust
        # and add just the ephemeral CA; never disable TLS verification.
        trust=issuer.directory/'trust.pem'
        system=Path('/etc/ssl/certs/ca-certificates.crt')
        trust.write_bytes((system.read_bytes() if system.exists() else b'')+b'\n'+issuer.ca.read_bytes())
        env['SSL_CERT_FILE']=str(trust)
        with tempfile.TemporaryFile() as api_log:
            proc=subprocess.Popen(['dotnet','run','--no-build','--project','src/LotoGames.Api','--urls','http://127.0.0.1:5080'],cwd=ROOT,env=env,stdout=api_log,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                for _ in range(45):
                    if proc.poll() is not None: raise RuntimeError('API stopped before OIDC acceptance')
                    try:
                        if request('/health')[0]==200: break
                    except OSError: pass
                    time.sleep(1)
                else: raise RuntimeError('API readiness timed out')
                admin,auditor=issuer.token(ADMIN),issuer.token(AUDITOR)
                check('OIDC-01 no token rejected',request('/api/v1/profile')[0]==401)
                check('OIDC-02 invalid token rejected',request('/api/v1/profile','invalid')[0]==401)
                a,p=request('/api/v1/profile',admin);check('OIDC-03 mapped admin',a==200 and p['subject']=='admin')
                a,p=request('/api/v1/profile',auditor);check('OIDC-04 mapped auditor',a==200 and p['subject']=='auditor')
                check('OIDC-05 granted session',request('/api/v1/sessions/'+ALLOWED,auditor)[0]==200)
                check('OIDC-06 denied session',request('/api/v1/sessions/'+DENIED,auditor)[0]==404)
                check('OIDC-07 admin session',request('/api/v1/sessions/'+DENIED,admin)[0]==200)
                for name,token in [('wrong audience',issuer.token(ADMIN,aud='other')),('wrong issuer',issuer.token(ADMIN,iss='https://invalid.example')),('expired',issuer.token(ADMIN,iat=int(time.time())-300,nbf=int(time.time())-300,exp=int(time.time())-120)),('unknown subject',issuer.token('demo-unmapped',role='admin')),('ID token',issuer.token(ADMIN,typ='JWT'))]:
                    check('OIDC extra '+name,request('/api/v1/profile',token)[0]==401)
                # A signed external role claim does not elevate the mapped auditor.
                check('OIDC extra external role ignored',request('/api/v1/sessions/'+DENIED,issuer.token(AUDITOR,role='admin'))[0]==404)
            finally:
                import signal
                try: os.killpg(proc.pid,signal.SIGTERM)
                except ProcessLookupError: pass
                try: proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL);proc.wait()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-api',action='store_true',required=True)
    parser.parse_args(); run_api()
