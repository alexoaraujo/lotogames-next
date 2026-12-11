"""Development-only public discovery/JWKS verification. No tokens or credentials transmitted."""
import base64
import json
import os
import re
import urllib.request

from auth0_development_preflight import AUTHORITY, NoRedirect, validate

def decode_uint(value):
    if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,2048}",value):
        raise ValueError("Invalid JWK integer")
    return int.from_bytes(base64.urlsafe_b64decode(value+"="*(-len(value)%4)), "big")

def validate_jwks(document):
    keys=document.get("keys") if isinstance(document,dict) else None
    if not isinstance(keys,list) or not keys or len(keys)>64:
        raise ValueError("Invalid JWKS key list")
    seen=set()
    usable=0
    for k in keys:
        if not isinstance(k,dict) or not isinstance(k.get("kid"),str) or not k["kid"] or k["kid"] in seen:
            raise ValueError("Invalid or duplicate JWK identifier")
        seen.add(k["kid"])
        if set(k)&{"d","p","q","dp","dq","qi","oth","k"}:
            raise ValueError("Private key material in JWKS")
        if k.get("kty")=="RSA" and k.get("use","sig")=="sig" and k.get("alg","RS256")=="RS256":
            n,e=decode_uint(k.get("n")),decode_uint(k.get("e"))
            if n.bit_length()<2048 or e<3 or e%2==0:
                raise ValueError("Invalid RSA signing key")
            usable+=1
    if not usable: raise ValueError("No usable RSA signing key")
    return usable

def read_public_json(opener, path):
    with opener.open(AUTHORITY+path,timeout=20) as response:
        data=response.read(262145)
    if len(data)>262144: raise ValueError("Provider response exceeds limit")
    return json.loads(data)

def main():
    if os.environ.get("LOTO_AUTH0_CONFIRM")!="verify-auth0-development-public-metadata":
        raise SystemExit("Explicit Development verification required")
    opener=urllib.request.build_opener(NoRedirect())
    validate(os.environ,read_public_json(opener,"/.well-known/openid-configuration"))
    count=validate_jwks(read_public_json(opener,"/.well-known/jwks.json"))
    print("PASS_AUTH0_DEVELOPMENT_DISCOVERY_JWKS_ONLY", "usable RSA keys:",count)
    print("HOLD_LOGIN_CALLBACK_LOGOUT_PASSWORD_RESET")

if __name__=="__main__": main()
