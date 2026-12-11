import unittest
from pathlib import Path
from tools.verify_neon_reader import verify, BASE, ALLOWED
R=Path(__file__).resolve().parents[1]
class Etapa13(unittest.TestCase):
    def test_reader_inventory(self):
        rows=[x for x in BASE.read_text().splitlines() if x.split('.',1)[0] in ALLOWED]
        self.assertEqual(verify(rows),26)
    def test_extra_privilege_detected(self):
        with self.assertRaises(ValueError): verify(BASE.read_text().splitlines())
    def test_missing_reader_object_detected(self):
        rows=[x for x in BASE.read_text().splitlines() if x.split('.',1)[0] in ALLOWED]
        with self.assertRaises(ValueError): verify(rows[1:])
    def test_remote_only_readonly(self):
        w=(R/'.github/workflows/neon-homologacao.yml').read_text()
        self.assertIn('LOTO_NEON_READER_PASSWORD',w);self.assertIn('LOTO_NEON_LAB_DB_READER',w)
        self.assertNotIn('MIGRATION_PASSWORD',w);self.assertNotIn('MIGRATION_ROLE',w)
        self.assertNotIn('db/migrations/',w);self.assertIn('workflow_dispatch',w)
        self.assertIn('refs/heads/preview',w);self.assertIn('environment: Neon-Homologacao',w);self.assertIn('LOTO_NEON_HOMOLOGATION_ENABLED',w)
    def test_psql_default_readonly(self):
        s=(R/'tools/neon_verify_reader.sh').read_text()
        self.assertIn('default_transaction_read_only=on',s);self.assertIn('verify-full',s)
        self.assertNotIn('db/tests/',s);self.assertNotIn('db/migrations/',s)
    def test_application_role_guard(self):
        self.assertIn('parsed.Username != "loto_lab_reader"',(R/'src/LotoGames.Api/Program.cs').read_text())
    def test_no_fixture_fallback_in_neon(self):
        p=(R/'src/LotoGames.Api/Program.cs').read_text()
        self.assertIn('fixture fallback disabled',p)
        self.assertIn('neonReadOnly && !HttpMethods.IsGet',p)
        self.assertIn('StatusCodes.Status403Forbidden',p)
    def test_bounded_workflows(self):
        for file in ('ci.yml','neon-homologacao.yml'):
            w=(R/'.github/workflows'/file).read_text()
            self.assertIn('timeout-minutes: 20',w)
            self.assertIn('retention-days: 7',w)
