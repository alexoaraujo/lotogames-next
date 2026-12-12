import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Auth0BffAudienceBoundaryTests(unittest.TestCase):
    def test_browser_bff_uses_identity_only(self):
        source = (ROOT / "src/LotoGames.Api/Modules/Security/Auth0WebLab.cs").read_text()
        self.assertNotIn('SetParameter("audience"', source)
        self.assertNotIn("LOTO_OIDC_AUDIENCE", source)
        self.assertIn("o.SaveTokens = false;", source)
        self.assertIn("ValidAudience = client", source)

    def test_bearer_resource_server_keeps_its_audience_validation(self):
        source = (ROOT / "src/LotoGames.Api/Modules/Security/OidcLab.cs").read_text()
        self.assertIn('Required("LOTO_OIDC_AUDIENCE")', source)
        self.assertIn("ValidAudience=audience", source)


if __name__ == "__main__":
    unittest.main()
