import json, os, urllib.request, urllib.error
BASE=os.environ.get('LOTO_TEST_BASE','http://127.0.0.1:5080')
TOKENS={}
def raw(path,body=None,token=None,method=None):
 headers={'Content-Type':'application/json'}
 if token:headers['Authorization']='Bearer '+token
 req=urllib.request.Request(BASE+path,data=json.dumps(body).encode() if body is not None else None,headers=headers,method=method)
 try:
  with urllib.request.urlopen(req,timeout=20) as r:
   b=r.read();return r.status,json.loads(b) if b else None
 except urllib.error.HTTPError as e:
  b=e.read();return e.code,json.loads(b) if b and 'json' in e.headers.get('Content-Type','') else None
def login(role):
 if role not in TOKENS:
  code,value=raw('/api/v1/auth/login',{'username':role,'password':os.environ['LOTO_LAB_'+role.upper()+'_PASSWORD']},method='POST')
  if code!=200:raise RuntimeError('lab login failed: '+str(code))
  TOKENS[role]=value['accessToken']
 return TOKENS[role]
def call(path,body=None,role='admin',method=None):
 return raw(path,body,login(role) if path!='/health' else None,method)
