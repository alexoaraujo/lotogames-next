"""Requires a disposable loto_audit database and the real API on loopback.
Run explicitly: python -m unittest discover -s tests/integration -v
"""
import concurrent.futures,json,unittest,uuid,urllib.request,urllib.error
BASE='http://127.0.0.1:5080'
def call(path,body=None):
 req=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=20) as r:return r.status,json.load(r)
 except urllib.error.HTTPError as e:return e.code,json.load(e)
class HttpIntegration(unittest.TestCase):
 def test_01_health(self):self.assertEqual(call('/health'),(200,{'status':'ok','mode':'postgres-lab'}))
 def test_02_catalog(self):
  code,items=call('/api/v1/catalog');self.assertEqual(code,200);self.assertEqual({r['id'] for r in items},{'video-bingo','bingo-net'})
 def test_03_history(self):
  code,p=call('/api/v1/plays');self.assertEqual(code,200);self.assertEqual(p[0]['recordedResult'],[3,17,26]);self.assertEqual(call('/api/v1/reconciliation')[1]['unbalancedCount'],0)
 def test_04_register_retry(self):
  data={'registrationKey':str(uuid.uuid4()),'publicAlias':'DEMO-retry'};a,p=call('/api/v1/players',data);b,q=call('/api/v1/players',data);self.assertEqual((a,b),(201,200));self.assertEqual(p,q)
 def test_05_reject_conflict(self):
  data={'registrationKey':str(uuid.uuid4()),'publicAlias':'DEMO-conflict'};self.assertEqual(call('/api/v1/players',data)[0],201);self.assertEqual(call('/api/v1/players',{**data,'publicAlias':'DEMO-other'})[0],409)
 def test_06_invalid(self):self.assertEqual(call('/api/v1/players',{'registrationKey':str(uuid.uuid4()),'publicAlias':'Real name'})[0],400)
 def test_07_concurrent(self):
  data={'registrationKey':str(uuid.uuid4()),'publicAlias':'DEMO-concurrent'}
  with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:results=list(ex.map(lambda _:call('/api/v1/players',data),range(12)))
  self.assertEqual(sorted(c for c,_ in results),[200]*11+[201]);self.assertEqual(len({p['id'] for _,p in results}),1);id=results[0][1]['id'];self.assertEqual(sum(p['id']==id for p in call('/api/v1/players')[1]),1)
