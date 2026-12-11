import unittest,uuid,concurrent.futures
from http_client import call,raw
class GovernanceLab(unittest.TestCase):
 def draft(self):
  version=int(uuid.uuid4().int%1000000000)+100
  code,v=call('/api/v1/catalog/versions',{'gameCode':'video-bingo','version':version,'note':'synthetic review'});self.assertEqual(code,201);return v['id']
 def transition(self,id,action,revision,role='admin'):
  return call('/api/v1/catalog/versions/'+id+'/transition',{'action':action,'revision':revision},role=role)[0]
 def test_21_review_flow(self):
  id=self.draft();self.assertEqual(self.transition(id,'publish_demo',0),409);self.assertEqual(self.transition(id,'submit',0),200);self.assertEqual(self.transition(id,'approve',1),403);self.assertEqual(self.transition(id,'approve',1,'auditor'),200);self.assertEqual(self.transition(id,'publish_demo',1),409);self.assertEqual(self.transition(id,'publish_demo',2),200)
  self.assertEqual(next(v for v in call('/api/v1/catalog/versions')[1] if v['id']==id)['status'],'draft')
 def test_22_review_concurrency(self):
  id=self.draft();self.assertEqual(self.transition(id,'submit',0),200)
  with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: codes=list(ex.map(lambda _:self.transition(id,'approve',1,'auditor'),range(8)))
  self.assertEqual(sorted(codes),[200]+[409]*7)
 def test_23_summary_authorized(self):
  self.assertEqual(raw('/api/v1/audit/summary')[0],401);code,v=call('/api/v1/audit/summary',role='auditor');self.assertEqual(code,200);self.assertEqual(v['mode'],'synthetic')
 def test_24_resource_list(self):
  code,v=call('/api/v1/sessions',role='auditor');self.assertEqual(code,200);self.assertTrue(all(x['id']=='50000000-0000-4000-8000-000000000001' for x in v));self.assertEqual(call('/api/v1/sessions/50000000-0000-4000-8000-000000000002',role='admin')[0],200);self.assertEqual(call('/api/v1/sessions/50000000-0000-4000-8000-000000000002',role='auditor')[0],404);self.assertEqual(call('/api/v1/sessions/'+str(uuid.uuid4()),role='auditor')[0],404)
