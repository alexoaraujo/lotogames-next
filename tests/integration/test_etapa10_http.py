import concurrent.futures, os, unittest, uuid
from http_client import call, raw, login
class ModernLab(unittest.TestCase):
 @classmethod
 def setUpClass(cls):login('admin');login('auditor')
 def test_08_missing_token(self):self.assertEqual(raw('/api/v1/players')[0],401)
 def test_09_bad_token(self):self.assertEqual(raw('/api/v1/catalog',token='0'*64)[0],401)
 def test_10_bad_password(self):self.assertEqual(raw('/api/v1/auth/login',{'username':'admin','password':'wrong'},method='POST')[0],401)
 def test_11_auditor_cannot_register(self):self.assertEqual(call('/api/v1/players',{'registrationKey':str(uuid.uuid4()),'publicAlias':'DEMO-denied'},role='auditor')[0],403)
 def test_12_profile_owner(self):
  a=call('/api/v1/profile',role='admin')[1];b=call('/api/v1/profile',role='auditor')[1];self.assertEqual((a['subject'],b['subject']),('admin','auditor'))
 def test_13_profile_revision(self):
  p=call('/api/v1/profile',role='auditor')[1];data={'displayAlias':'DEMO-revised','revision':p['revision']};code,new=call('/api/v1/profile',data,role='auditor',method='PUT');self.assertEqual(code,200);self.assertEqual(new['revision'],p['revision']+1);self.assertEqual(call('/api/v1/profile',data,role='auditor',method='PUT')[0],409)
 def test_14_catalog_draft_concurrent(self):
  data={'gameCode':'video-bingo','version':2,'note':'synthetic test'}
  with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:results=list(ex.map(lambda _:call('/api/v1/catalog/versions',data),range(8)))
  self.assertEqual(sorted(c for c,_ in results),[201]+[409]*7);self.assertEqual(sum(v['version']==2 and v['gameCode']=='video-bingo' for v in call('/api/v1/catalog/versions')[1]),1)
 def test_15_auditor_cannot_create_version(self):self.assertEqual(call('/api/v1/catalog/versions',{'gameCode':'video-bingo','version':3,'note':'demo'},role='auditor')[0],403)
 def test_16_schedule(self):self.assertEqual(call('/api/v1/schedule')[1][0]['legacyState'],11)
 def test_17_session_detail(self):self.assertEqual(call('/api/v1/sessions/50000000-0000-4000-8000-000000000001')[1]['state'],'closed');self.assertEqual(call('/api/v1/sessions/'+str(uuid.uuid4()))[0],404)
 def test_18_statement(self):
  from decimal import Decimal
  code,rows=call('/api/v1/statements');self.assertEqual(code,200);self.assertEqual(sum(Decimal(r['amount']) for r in rows),0);self.assertTrue(all(r['unit']=='CREDIT' for r in rows))
 def test_19_reconciliation(self):self.assertTrue(all(r['balanced'] for r in call('/api/v1/reconciliation/details')[1]))
 def test_20_logout_revokes(self):
  code,v=raw('/api/v1/auth/login',{'username':'auditor','password':os.environ['LOTO_LAB_AUDITOR_PASSWORD']},method='POST');self.assertEqual(code,200);t=v['accessToken'];self.assertEqual(raw('/api/v1/auth/logout',token=t,method='POST')[0],204);self.assertEqual(raw('/api/v1/profile',token=t)[0],401)
