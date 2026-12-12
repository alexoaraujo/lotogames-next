"""Read-only Auth0 Development discovery preflight. No secrets or token requests."""
import json
import os
import urllib.request

AUTHORITY = "https://lotogames.us.auth0.com"
ISSUER = AUTHORITY + "/"
AUDIENCE = "https://api.lotogames.dev"

def validate(config, discovery):
    for key, expected in {
        "LOTO_OIDC_AUTHORITY": AUTHORITY,
        "LOTO_OIDC_ISSUER": ISSUER,
        "LOTO_OIDC_AUDIENCE": AUDIENCE,
        "LOTO_OIDC_CLIENT_ID": "4kmiZJKgkc694tDmdyAJxfxNPKSPhTDm",
    }.items():
        if config.get(key) != expected:
            raise ValueError("Invalid binding: " + key)
    for key, expected in {
        "issuer": ISSUER,
        "authorization_endpoint": AUTHORITY + "/authorize",
        "token_endpoint": AUTHORITY + "/oauth/token",
        "jwks_uri": AUTHORITY + "/.well-known/jwks.json",
    }.items():
        if discovery.get(key) != expected:
            raise ValueError("Invalid discovery: " + key)
    for key, value in {
        "code_challenge_methods_supported": "S256",
        "response_types_supported": "code",
        "id_token_signing_alg_values_supported": "RS256",
    }.items():
        if not isinstance(discovery.get(key), list) or value not in discovery[key]:
            raise ValueError("Missing discovery capability: " + key)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected discovery redirect")

def main():
    opener = urllib.request.build_opener(NoRedirect())
    with opener.open(AUTHORITY + "/.well-known/openid-configuration", timeout=15) as response:
        data = json.loads(response.read(262144))
    validate(os.environ, data)
    print("PASS_AUTH0_DEVELOPMENT_DISCOVERY_ONLY")

if __name__ == "__main__":
    main()
