import base64
import sys
import unittest
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from auth0_live_metadata import validate_jwks

class Auth0LiveMetadata(unittest.TestCase):
    def key(self):
        return dict(kty="RSA",kid="synthetic",alg="RS256",use="sig",
                    n=base64.urlsafe_b64encode(bytes([128])+bytes(255)).decode().rstrip("="),e="AQAB")
    def test_usable_signing_key(self):
        self.assertEqual(validate_jwks({"keys":[self.key()]}),1)
    def test_reject_bad_keys(self):
        k=self.key()
        for keys in [[],[k,k],[dict(k,n="AA")],[dict(k,e="Ag")],[dict(k,d="AA")],[dict(k,use="enc")],[dict(k,alg="HS256")],[dict(k,n="!")]]:
            with self.subTest(keys=keys),self.assertRaises(ValueError):
                validate_jwks({"keys":keys})
    def test_protected_workflow_contract(self):
        w=yaml.load((ROOT/".github/workflows/auth0-development.yml").read_text(),Loader=yaml.BaseLoader)
        self.assertEqual(set(w["on"]),{"workflow_dispatch"})
        a=w["jobs"]["admission"]
        self.assertNotIn("environment",a)
        self.assertNotIn("secrets.",str(a))
        gate=a["steps"][0]
        for expected in ["refs/heads/development","github.sha == inputs.approved_sha",
                         "verify-auth0-development-public-metadata","LOTO_AUTH0_DEVELOPMENT_HOMOLOGATION_ENABLED",
                         "alexoaraujo/lotogames-next"]:
            self.assertIn(expected,gate["env"]["ADMISSION_ALLOWED"])
        self.assertEqual(gate["run"],'test "$ADMISSION_ALLOWED" = true')
        v=w["jobs"]["verify_auth0"]
        self.assertEqual(v["needs"],"admission")
        self.assertEqual(v["environment"],"Development")
        self.assertEqual(v["steps"][0]["env"],{"LOTO_OIDC_CLIENT_SECRET":"${{ secrets.LOTO_OIDC_CLIENT_SECRET }}"})
        self.assertNotIn("secrets.",str(v["steps"][1:]))
        self.assertEqual(w["permissions"],{"contents":"read"})
