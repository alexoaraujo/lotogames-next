import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import auth0_development_preflight as p

class Auth0PreflightTests(unittest.TestCase):
    def setUp(self):
        self.config = dict(LOTO_OIDC_AUTHORITY=p.AUTHORITY, LOTO_OIDC_ISSUER=p.ISSUER,
                           LOTO_OIDC_AUDIENCE=p.AUDIENCE,
                           LOTO_OIDC_CLIENT_ID="4kmiZJKgkc694tDmdyAJxfxNPKSPhTDm")
        self.discovery = dict(issuer=p.ISSUER, authorization_endpoint=p.AUTHORITY+"/authorize",
                              token_endpoint=p.AUTHORITY+"/oauth/token", jwks_uri=p.AUTHORITY+"/.well-known/jwks.json",
                              code_challenge_methods_supported=["S256"], response_types_supported=["code"],
                              id_token_signing_alg_values_supported=["RS256"])
    def test_valid(self):
        p.validate(self.config, self.discovery)
    def test_every_binding_required(self):
        for key in self.config:
            with self.subTest(key=key), self.assertRaises(ValueError):
                p.validate({**self.config, key:"wrong"}, self.discovery)
    def test_every_discovery_field_required(self):
        for key in self.discovery:
            with self.subTest(key=key), self.assertRaises(ValueError):
                p.validate(self.config, {**self.discovery, key:None})
