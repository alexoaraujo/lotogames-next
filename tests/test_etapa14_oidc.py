import base64,json,ssl,subprocess,time,unittest,urllib.request,urllib.error
from pathlib import Path
from tools.oidc_disposable import disposable_issuer,ADMIN,AUDITOR,AUDIENCE,KID

class DisposableOidc(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.ctx=disposable_issuer();cls.issuer=cls.ctx.__enter__();cls.ssl=ssl.create_default_context(cafile=str(cls.issuer.ca))
 @classmethod
 def tearDownClass(cls):cls.ctx.__exit__(None,None,None)
 def fetch(self,path,context=None):
  with urllib.request.urlopen(self.issuer.url+path,context=context or self.ssl,timeout=5) as r:return json.load(r)
 def decode(self,s):return base64.urlsafe_b64decode(s+'='*(-len(s)%4))
 def test_discovery_over_verified_tls(self):
  d=self.fetch('/.well-known/openid-configuration');self.assertEqual(d['issuer'],self.issuer.url);self.assertEqual(d['jwks_uri'],self.issuer.url+'/jwks')
 def test_untrusted_certificate_rejected(self):
  with self.assertRaises(urllib.error.URLError):self.fetch('/jwks',ssl.create_default_context())
 def test_jwks_key(self):
  j=self.fetch('/jwks')['keys'][0];self.assertEqual((j['kid'],j['alg'],j['e']),(KID,'RS256','AQAB'));self.assertEqual(len(self.decode(j['n'])),256)
 def test_token_claims(self):
  h,p,s=self.issuer.token(ADMIN).split('.');header=json.loads(self.decode(h));claims=json.loads(self.decode(p));self.assertEqual(header['typ'],'at+jwt');self.assertEqual((claims['iss'],claims['aud'],claims['sub']),(self.issuer.url,AUDIENCE,ADMIN));self.assertGreater(claims['exp'],int(time.time()))
 def test_distinct_subjects(self):
  self.assertNotEqual(json.loads(self.decode(self.issuer.token(ADMIN).split('.')[1]))['sub'],json.loads(self.decode(self.issuer.token(AUDITOR).split('.')[1]))['sub'])
 def test_rsa_signature(self):
  h,p,s=self.issuer.token(ADMIN).split('.');sig=self.issuer.directory/'test.sig';sig.write_bytes(self.decode(s));cmd=['openssl','dgst','-sha256','-verify',str(self.issuer.public_key),'-signature',str(sig)]
  self.assertEqual(subprocess.run(cmd,input=(h+'.'+p).encode(),capture_output=True).returncode,0)
  self.assertNotEqual(subprocess.run(cmd,input=(h+'.'+p+'x').encode(),capture_output=True).returncode,0)
 def test_no_public_token_endpoint(self):
  with self.assertRaises(urllib.error.HTTPError) as e:self.fetch('/token')
  self.assertEqual(e.exception.code,404)
 def test_loopback_only(self):self.assertEqual(self.issuer.server.server_address[0],'127.0.0.1')
