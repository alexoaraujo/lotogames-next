import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Auth0RealE2EContractTests(unittest.TestCase):
    def test_real_e2e_python_script_parses(self):
        script = (ROOT / "tools/auth0_real_e2e.py").read_text()
        ast.parse(script)

    def test_live_workflow_is_development_only_and_never_runs_on_pull_requests(self):
        workflow = (ROOT / ".github/workflows/auth0-real-e2e.yml").read_text()
        self.assertIn("on:\n  workflow_dispatch:\n", workflow)
        self.assertIn("environment: Development", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("github.event_name == 'workflow_dispatch'", workflow)
        self.assertIn("github.ref == 'refs/heads/development'", workflow)
        self.assertNotIn("  push:", workflow)
        self.assertNotIn("pull_request:", workflow)

    def test_exact_sha_and_auditor_subject_are_gated(self):
        workflow = (ROOT / ".github/workflows/auth0-real-e2e.yml").read_text()
        self.assertIn("LOTO_AUTH0_E2E_APPROVED_SHA", workflow)
        self.assertIn('test "$APPROVED_SHA" = "$GITHUB_SHA"', workflow)
        self.assertIn("auth0|6b1c4609c946aee606ca0633", workflow)
        self.assertIn("auth0|6b1cb1801528dde4dc8bc38f", workflow)
        self.assertIn("LOTO_OIDC_AUDITOR_SUB", workflow)
        self.assertIn("LOTO_OIDC_ADMIN_SUB", workflow)

    def test_credentials_are_environment_secrets_not_literals(self):
        workflow = (ROOT / ".github/workflows/auth0-real-e2e.yml").read_text()
        for name in (
            "LOTO_OIDC_CLIENT_SECRET",
            "LOTO_E2E_AUDITOR_USERNAME",
            "LOTO_E2E_AUDITOR_PASSWORD",
            "LOTO_E2E_ADMIN_USERNAME",
            "LOTO_E2E_ADMIN_PASSWORD",
        ):
            self.assertIn("secrets." + name, workflow)

    def test_real_e2e_uses_https_loopback_and_no_neon(self):
        script = (ROOT / "tools/auth0_real_e2e.py").read_text()
        self.assertIn('BASE = "https://localhost:7043"', script)
        self.assertIn('app_env.pop("LOTO_LAB_DB", None)', script)
        self.assertIn('app_env.pop("LOTO_LAB_DB_EXPECTED_HOST", None)', script)
        self.assertIn('LOTO_E2E_DIAGNOSTICS_ENABLED', script)
        self.assertIn('playwright.chromium.launch', script)

    def test_real_e2e_preserves_tls_and_credential_origin(self):
        script = (ROOT / "tools/auth0_real_e2e.py").read_text()
        workflow = (ROOT / ".github/workflows/auth0-real-e2e.yml").read_text()
        self.assertNotIn("ignore_https_errors=True", script)
        self.assertIn("guard_input(page, password_input)", script)
        self.assertIn('target.hostname != AUTH0_HOST', script)
        self.assertIn("NODE_EXTRA_CA_CERTS", script)
        self.assertIn("libnss3-tools", workflow)
        self.assertIn("COPIED_SESSION_COOKIE_NOT_REVOKED", script)

    def test_form_origin_failure_evidence_is_origin_only(self):
        script = (ROOT / "tools/auth0_real_e2e.py").read_text()
        self.assertIn('"UNEXPECTED_AUTH0_FORM_DESTINATION:"', script)
        self.assertIn('safe_host = target.hostname or "missing"', script)
        self.assertIn('safe_scheme = target.scheme or "missing"', script)
        self.assertIn("el.form.getAttribute('action')", script)
        self.assertNotIn("el.form.action", script)
        self.assertNotIn('target.geturl()', script)

    def test_public_login_probe_records_only_form_origin_class(self):
        workflow = (ROOT / ".github/workflows/auth0-cloud-lab.yml").read_text()
        self.assertIn('result["form_action_host_class"]', workflow)
        self.assertIn('result["form_action_scheme"]', workflow)
        self.assertIn("el.form.getAttribute('action')", workflow)
        self.assertIn("urljoin(page.url, form_action or page.url)", workflow)
        self.assertIn('result["form_action_port_class"]', workflow)
        self.assertNotIn('result["form_action_url"]', workflow)

    def test_recovery_requires_explicit_mailbox_approval(self):
        script = (ROOT / "tools/auth0_real_e2e.py").read_text()
        workflow = (ROOT / ".github/workflows/auth0-real-e2e.yml").read_text()
        self.assertIn("HOLD_MAILBOX_CONTROL_NOT_APPROVED", script)
        self.assertIn("HOLD_MAILBOX_CONTROL_NOT_APPROVED", script)
        self.assertIn("LOTO_E2E_RECOVERY_APPROVED_ROLE", workflow)

    def test_recovery_hold_does_not_fail_successful_core_authentication(self):
        script = (ROOT / "tools/auth0_real_e2e.py").read_text()
        self.assertIn("core_roles_pass = all(", script)
        self.assertIn('result["status"] = "PASS_CORE_E2E_RECOVERY_HOLD"', script)
        self.assertIn('result["status"] = "HOLD_AUTHENTICATION_OR_RECOVERY"', script)

    def test_recovery_evidence_does_not_claim_mailbox_or_reset_completion(self):
        script = (ROOT / "tools/auth0_real_e2e.py").read_text()
        self.assertIn('"email_delivery": "NOT_VERIFIED_BY_RUNNER"', script)
        self.assertIn('"password_reset_completion": "NOT_PERFORMED"', script)

    def test_synthetic_web_harness_exercises_both_role_policies(self):
        harness = (ROOT / "tests/WebSessionHarness/Program.cs").read_text()
        self.assertIn('LOTO_E2E_DIAGNOSTICS_ENABLED', harness)
        self.assertIn('"/auth/e2e/role/"', harness)
        self.assertIn('oppositeRole', harness)

    def test_role_probes_are_opt_in_and_cookie_scheme_specific(self):
        source = (ROOT / "src/LotoGames.Api/Modules/Security/Auth0WebLab.cs").read_text()
        self.assertIn('LOTO_E2E_DIAGNOSTICS_ENABLED', source)
        self.assertIn('new AuthorizationPolicyBuilder(Cookie).RequireRole("admin")', source)
        self.assertIn('new AuthorizationPolicyBuilder(Cookie).RequireRole("auditor")', source)
        self.assertIn('"/auth/e2e/role/reader"', source)


if __name__ == "__main__":
    unittest.main()
