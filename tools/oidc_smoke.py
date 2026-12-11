"""Optional, manual, loopback-only OIDC acceptance test. Requires real lab access tokens.
Never print or persist the supplied tokens. No provider is provisioned by this tool.
"""
import json
import os
import urllib.error
import urllib.request
BASE = 'http://127.0.0.1:5080'
ALLOWED = '50000000-0000-4000-8000-000000000001'
DENIED = '50000000-0000-4000-8000-000000000002'

def request(path, token=None):
    headers = {'Accept': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(BASE + path, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read()
            return resp.status, json.loads(body) if body else None
    except urllib.error.HTTPError as exc:
        return exc.code, None

def check(label, condition):
    if not condition:
        raise RuntimeError(label + ' failed')
    print(label + ': PASS')

def main():
    if os.environ.get('LOTO_OIDC_SMOKE_CONFIRM') != 'oidc-synthetic-only':
        raise SystemExit('Explicit laboratory confirmation required')
    admin = os.environ.get('LOTO_OIDC_ADMIN_TOKEN')
    auditor = os.environ.get('LOTO_OIDC_AUDITOR_TOKEN')
    if not admin or not auditor or admin == auditor:
        raise SystemExit('Two distinct, valid laboratory access tokens required')
    check('OIDC-01 no token rejected', request('/api/v1/profile')[0] == 401)
    check('OIDC-02 invalid token rejected', request('/api/v1/profile', 'invalid')[0] == 401)
    status, profile = request('/api/v1/profile', admin)
    check('OIDC-03 mapped admin', status == 200 and profile['subject'] == 'admin')
    status, profile = request('/api/v1/profile', auditor)
    check('OIDC-04 mapped auditor', status == 200 and profile['subject'] == 'auditor')
    check('OIDC-05 granted session', request('/api/v1/sessions/'+ALLOWED, auditor)[0] == 200)
    check('OIDC-06 denied session', request('/api/v1/sessions/'+DENIED, auditor)[0] == 404)
    check('OIDC-07 admin session', request('/api/v1/sessions/'+DENIED, admin)[0] == 200)

if __name__ == '__main__':
    main()
