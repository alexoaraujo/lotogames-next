"""Loopback-only web OIDC negative integration checks. No provider login or real credentials."""
import http.client
import os
from pathlib import Path
import secrets
import ssl
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "src/LotoGames.Api"
DLL = APP / "bin/Debug/net10.0/LotoGames.Api.dll"

def main():
    if os.environ.get("LOTO_WEB_CI_CONFIRM") != "disposable-synthetic-only":
        raise SystemExit("Explicit synthetic confirmation required")
    env = {k:v for k,v in os.environ.items() if not k.startswith(("LOTO_", "ASPNETCORE_", "DOTNET_"))}
    env.update(LOTO_OIDC_WEB_ENABLED="true",
               LOTO_OIDC_AUTHORITY="https://lotogames.us.auth0.com",
               LOTO_OIDC_ISSUER="https://lotogames.us.auth0.com/",
               LOTO_OIDC_AUDIENCE="https://api.lotogames.dev",
               LOTO_OIDC_CLIENT_ID="synthetic-test-client",
               LOTO_OIDC_CLIENT_SECRET=secrets.token_hex(32),
               LOTO_OIDC_ADMIN_SUB="synthetic-admin",
               LOTO_OIDC_AUDITOR_SUB="synthetic-auditor",
               ASPNETCORE_ENVIRONMENT="Development")
    with tempfile.TemporaryDirectory(prefix="loto-web-ci-") as d:
        p = Path(d)
        cert, key, pfx = (p / n for n in ("tls.pem","tls.key","tls.pfx"))
        password = secrets.token_hex(24)
        def openssl(*args):
            subprocess.run(["openssl", *map(str,args)], check=True, capture_output=True, timeout=20)
        openssl("req","-x509","-newkey","rsa:2048","-nodes","-keyout",key,"-out",cert,
                "-days","1","-subj","/CN=localhost","-addext","subjectAltName=DNS:localhost",
                "-addext","basicConstraints=critical,CA:TRUE")
        openssl("pkcs12","-export","-out",pfx,"-inkey",key,"-in",cert,"-passout","pass:"+password)
        env.update(ASPNETCORE_Kestrel__Certificates__Default__Path=str(pfx),
                   ASPNETCORE_Kestrel__Certificates__Default__Password=password,
                   HOME=d)
        if os.environ.get("LOTO_WEB_CI_DIST") == "built-react":
            env["LOTO_WEB_DIST"] = str(ROOT / "apps/web/dist")
        cmd = ["dotnet",str(DLL),"--urls","https://127.0.0.1:7043;http://127.0.0.1:7080"]
        # Bad configuration must fail before binding any listener.
        for label,changes in [
            ("missing client secret",{"LOTO_OIDC_CLIENT_SECRET":""}),
            ("wrong authority",{"LOTO_OIDC_AUTHORITY":"https://invalid.example"}),
            ("same subjects",{"LOTO_OIDC_AUDITOR_SUB":"synthetic-admin"}),
            ("invalid opt-in",{"LOTO_OIDC_WEB_ENABLED":"yes"}),
        ]:
            r = subprocess.run(cmd,cwd=APP,env={**env,**changes},capture_output=True,timeout=20)
            if r.returncode == 0 or b"InvalidOperationException" not in r.stderr+r.stdout:
                raise AssertionError(label+" did not fail closed")
            print("PASS startup:",label,flush=True)
        tls = ssl.create_default_context(cafile=str(cert))
        def request(path, method="GET", headers=None, secure=True):
            # Verify the ephemeral certificate, never disable TLS checks.
            conn = (http.client.HTTPSConnection("localhost",7043,context=tls,timeout=8)
                    if secure else http.client.HTTPConnection("localhost",7080,timeout=8))
            try:
                conn.request(method,path,headers=headers or {})
                r=conn.getresponse()
                return r.status,r.read(65536)
            finally: conn.close()
        with tempfile.TemporaryFile() as log:
            proc=subprocess.Popen(cmd,cwd=APP,env=env,stdout=log,stderr=subprocess.STDOUT)
            try:
                for _ in range(40):
                    if proc.poll() is not None: raise RuntimeError("Web lab stopped before readiness")
                    try:
                        if request("/health")[0]==200: break
                    except OSError: pass
                    time.sleep(1)
                else: raise RuntimeError("Web lab readiness timeout")
                cases=[
                    ("home", "/", "GET", {}, True, 200),
                    ("unauthenticated web session","/auth/session","GET",{},True,401),
                    ("forged web cookie","/auth/session","GET",{"Cookie":"__Host-LotoWeb=forged"},True,401),
                    ("bearer is not web session","/auth/session","GET",{"Authorization":"Bearer invalid"},True,401),
                    ("forged cookie is not API credential","/api/v1/profile","GET",{"Cookie":"__Host-LotoWeb=forged"},True,401),
                    ("unauthenticated API","/api/v1/profile","GET",{},True,401),
                    ("callback missing state","/callback?code=synthetic","GET",{},True,400),
                    ("callback forged state","/callback?code=synthetic&state=forged","GET",{},True,400),
                    ("logout without session","/auth/logout","POST",{"Origin":"https://localhost:7043"},True,401),
                    ("GET logout forbidden","/auth/logout","GET",{},True,405),
                    ("wrong host","/auth/session","GET",{"Host":"invalid.example"},True,400),
                    ("plain HTTP session","/auth/session","GET",{},False,400),
                    ("plain HTTP callback","/callback","GET",{},False,400),
                    ("unauthenticated cookie catalog","/auth/catalog","GET",{},True,401),
                ]
                if "LOTO_WEB_DIST" in env:
                    cases.extend([("React entry","/app/","GET",{},True,200),
                                  ("React entry wrong host","/app/","GET",{"Host":"invalid.example"},True,400),
                                  ("React entry HTTP","/app/","GET",{},False,400),
                                  ("source not exposed","/app/src/main.tsx","GET",{},True,404),
                                  ("PWA manifest","/app/manifest.webmanifest","GET",{},True,200),
                                  ("PWA service worker","/app/sw.js","GET",{},True,200),
                                  ("PWA icon 192","/app/icon-192.png","GET",{},True,200),
                                  ("PWA icon 512","/app/icon-512.png","GET",{},True,200),
                                  ("PWA worker wrong host","/app/sw.js","GET",{"Host":"invalid.example"},True,400)])
                    import re
                    index=request("/app/")[1].decode()
                    asset=re.search(r'src="(\./assets/[^"]+\.js)"',index)
                    if not asset: raise AssertionError("React asset reference missing")
                    cases.append(("React JS asset","/app/"+asset.group(1)[2:],"GET",{},True,200))
                for label,path,method,headers,secure,expected in cases:
                    actual,_=request(path,method,headers,secure)
                    if actual!=expected: raise AssertionError(f"{label}: expected {expected}, got {actual}")
                    print("PASS HTTP:",label,flush=True)
            finally:
                proc.terminate()
                try: proc.wait(timeout=10)
                except subprocess.TimeoutExpired: proc.kill();proc.wait()
    print("PASS 4 startup + HTTP boundaries; no live provider login",flush=True)

if __name__=="__main__":
    main()
