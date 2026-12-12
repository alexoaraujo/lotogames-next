#!/usr/bin/env python3
"""Real Auth0 browser E2E on a disposable GitHub-hosted VM.

Only sanitized pass/fail evidence is written. Credentials, tokens, callback query
strings, browser traces, screenshots and application logs are never uploaded.
"""
import json
import os
import re
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, urlsplit, urljoin

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "src" / "LotoGames.Api"
DLL = APP / "bin" / "Debug" / "net10.0" / "LotoGames.Api.dll"
BASE = "https://localhost:7043"
AUTH0_HOST = "lotogames.us.auth0.com"
EVIDENCE = ROOT / "evidence" / "auth0-real-e2e.json"


class E2EFailure(Exception):
    pass


def require_environment():
    required = (
        "LOTO_OIDC_AUTHORITY",
        "LOTO_OIDC_ISSUER",
        "LOTO_OIDC_AUDIENCE",
        "LOTO_OIDC_CLIENT_ID",
        "LOTO_OIDC_CLIENT_SECRET",
        "LOTO_OIDC_ADMIN_SUB",
        "LOTO_OIDC_AUDITOR_SUB",
        "LOTO_E2E_ADMIN_USERNAME",
        "LOTO_E2E_ADMIN_PASSWORD",
        "LOTO_E2E_AUDITOR_USERNAME",
        "LOTO_E2E_AUDITOR_PASSWORD",
    )
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        raise E2EFailure("MISSING_REQUIRED_BINDINGS:" + ",".join(missing))
    if os.environ["LOTO_OIDC_AUTHORITY"].rstrip("/") != "https://" + AUTH0_HOST:
        raise E2EFailure("AUTHORITY_MISMATCH")
    if os.environ["LOTO_OIDC_ISSUER"] != "https://" + AUTH0_HOST + "/":
        raise E2EFailure("ISSUER_MISMATCH")
    if os.environ["LOTO_OIDC_ADMIN_SUB"] == os.environ["LOTO_OIDC_AUDITOR_SUB"]:
        raise E2EFailure("ROLE_SUBJECTS_MUST_BE_DISTINCT")
    if os.environ["LOTO_E2E_ADMIN_USERNAME"] == os.environ["LOTO_E2E_AUDITOR_USERNAME"]:
        raise E2EFailure("ROLE_TEST_ACCOUNTS_MUST_BE_DISTINCT")


def run_openssl(args):
    try:
        subprocess.run(
            ["openssl", *map(str, args)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=30,
        )
    except Exception as exc:
        raise E2EFailure("EPHEMERAL_TLS_CERTIFICATE_SETUP_FAILED") from exc


def require_auth0_origin(page):
    target = urlsplit(page.url)
    if (target.scheme != "https" or target.hostname != AUTH0_HOST
            or target.port not in (None, 443) or target.username or target.password):
        raise E2EFailure("UNEXPECTED_AUTH0_ORIGIN")


def guard_input(page, element):
    require_auth0_origin(page)
    # Read the HTML attribute, not HTMLFormElement.action: named form controls
    # can shadow that DOM property (DOM clobbering). A missing/empty action
    # follows browser semantics and submits to the current document URL.
    action = element.evaluate("(el) => el.form ? el.form.getAttribute('action') : null")
    if action is not None and not isinstance(action, str):
        raise E2EFailure("AUTH0_FORM_ACTION_ATTRIBUTE_INVALID")
    target = urlsplit(urljoin(page.url, action or page.url))
    if (target.scheme != "https" or target.hostname != AUTH0_HOST
            or target.port not in (None, 443) or target.username or target.password):
        # Record origin only: never expose query strings, state, credentials or full URLs.
        safe_host = target.hostname or "missing"
        safe_port = f":{target.port}" if target.port else ""
        safe_scheme = target.scheme or "missing"
        raise E2EFailure(
            "UNEXPECTED_AUTH0_FORM_DESTINATION:"
            + safe_scheme + "://" + safe_host + safe_port
        )


def submit_auth0_form(page):
    require_auth0_origin(page)
    submit = page.locator('button[type="submit"], input[type="submit"]').first
    if submit.count():
        submit.click(timeout=15000)
        return
    fallback = page.get_by_role("button", name=re.compile(r"continue|log in|login|entrar|send", re.I)).first
    if not fallback.count():
        raise E2EFailure("AUTH0_FORM_SUBMIT_CONTROL_NOT_FOUND")
    fallback.click(timeout=15000)


def visible_first(page, selectors):
    for selector in selectors:
        candidate = page.locator(selector).first
        if candidate.count() and candidate.is_visible():
            return candidate
    raise E2EFailure("AUTH0_EXPECTED_INPUT_NOT_FOUND")


def auth0_login(page, username, password):
    page.goto(BASE + "/auth/login", wait_until="domcontentloaded", timeout=45000)
    user = visible_first(page, (
        'input[name="username"]',
        'input[name="email"]',
        'input[type="email"]',
        'input[autocomplete="username"]',
    ))
    guard_input(page, user)
    user.fill(username)
    password_input = page.locator('input[type="password"]').first
    if not password_input.count() or not password_input.is_visible():
        submit_auth0_form(page)
        password_input.wait_for(state="visible", timeout=20000)
    guard_input(page, password_input)
    password_input.fill(password)
    submit_auth0_form(page)
    try:
        page.wait_for_url(
            lambda value: urlsplit(value).scheme == "https"
            and urlsplit(value).hostname == "localhost"
            and urlsplit(value).port == 7043,
            timeout=60000,
        )
    except PlaywrightTimeoutError as exc:
        raise E2EFailure("AUTH0_LOGIN_DID_NOT_RETURN_TO_LOCAL_CALLBACK") from exc


def check_cookie(context, name, same_site):
    matches = [item for item in context.cookies(BASE) if item.get("name") == name]
    if len(matches) != 1:
        raise E2EFailure("EXPECTED_SESSION_COOKIE_MISSING")
    cookie = matches[0]
    if not cookie.get("secure") or not cookie.get("httpOnly"):
        raise E2EFailure("SESSION_COOKIE_SECURITY_ATTRIBUTES_INVALID")
    if cookie.get("path") != "/" or cookie.get("sameSite") != same_site:
        raise E2EFailure("SESSION_COOKIE_SCOPE_ATTRIBUTES_INVALID")
    # Session cookies use expires=-1; their lifetime is enforced server-side.
    expires = cookie.get("expires", -1)
    if expires != -1 and expires <= time.time():
        raise E2EFailure("SESSION_COOKIE_EXPIRY_INVALID")


def verify_identity(browser, username, password, expected_role):
    record = {
        "login": "HOLD",
        "session_role": "HOLD",
        "session_cookie": "HOLD",
        "csrf_cookie": "HOLD",
        "reader_access": "HOLD",
        "role_access": "HOLD",
        "opposite_role_denied": "HOLD",
        "logout_redirect": "HOLD",
        "session_revoked": "HOLD",
    }
    context = browser.new_context(ignore_https_errors=False)
    page = context.new_page()
    try:
        auth0_login(page, username, password)
        record["login"] = "PASS"
        session = page.request.get(BASE + "/auth/session", timeout=20000)
        if session.status != 200:
            raise E2EFailure("AUTHENTICATED_SESSION_ENDPOINT_NOT_200")
        payload = session.json()
        if payload.get("role") != expected_role or not isinstance(payload.get("csrf"), str) or not payload["csrf"]:
            raise E2EFailure("AUTH0_SUBJECT_ROLE_MAPPING_MISMATCH")
        csrf = payload["csrf"]
        record["session_role"] = "PASS"
        check_cookie(context, "__Host-LotoWeb", "Lax")
        record["session_cookie"] = "PASS"
        old_cookie = next(item["value"] for item in context.cookies(BASE) if item["name"] == "__Host-LotoWeb")
        check_cookie(context, "__Host-LotoCSRF", "Strict")
        record["csrf_cookie"] = "PASS"

        catalog = page.request.get(BASE + "/auth/catalog", timeout=20000)
        if catalog.status != 200:
            raise E2EFailure("COOKIE_AUTHENTICATED_CATALOG_NOT_200")
        reader = page.request.get(BASE + "/auth/e2e/role/reader", timeout=20000)
        if reader.status != 204:
            raise E2EFailure("READER_POLICY_CHECK_FAILED")
        record["reader_access"] = "PASS"

        allowed = page.request.get(BASE + "/auth/e2e/role/" + expected_role, timeout=20000)
        if allowed.status != 204:
            raise E2EFailure("EXPECTED_ROLE_POLICY_CHECK_FAILED")
        record["role_access"] = "PASS"
        opposite = "admin" if expected_role == "auditor" else "auditor"
        denied = page.request.get(BASE + "/auth/e2e/role/" + opposite, timeout=20000)
        if denied.status != 403:
            raise E2EFailure("OPPOSITE_ROLE_POLICY_WAS_NOT_DENIED")
        record["opposite_role_denied"] = "PASS"

        logout = page.request.post(
            BASE + "/auth/logout",
            headers={"Origin": BASE, "X-Loto-CSRF": csrf},
            max_redirects=0,
            timeout=20000,
        )
        if logout.status != 302:
            raise E2EFailure("CSRF_PROTECTED_LOGOUT_DID_NOT_REDIRECT")
        location = logout.headers.get("location", "")
        target = urlsplit(location)
        query = parse_qs(target.query)
        if target.scheme != "https" or target.hostname != AUTH0_HOST or target.path != "/v2/logout":
            raise E2EFailure("AUTH0_LOGOUT_DESTINATION_INVALID")
        if query.get("returnTo") != [BASE + "/"]:
            raise E2EFailure("AUTH0_LOGOUT_RETURN_URL_INVALID")
        record["logout_redirect"] = "PASS"
        page.goto(location, wait_until="domcontentloaded", timeout=45000)
        page.wait_for_url(BASE + "/", timeout=45000)
        after = page.request.get(BASE + "/auth/session", timeout=20000)
        if after.status != 401:
            raise E2EFailure("SESSION_REMAINS_VALID_AFTER_LOGOUT")
        remaining = [item for item in context.cookies(BASE) if item.get("name") == "__Host-LotoWeb"]
        if remaining:
            raise E2EFailure("SESSION_COOKIE_REMAINS_AFTER_LOGOUT")
        replay = page.request.get(BASE + "/auth/session", headers={"Cookie": "__Host-LotoWeb=" + old_cookie}, max_redirects=0, timeout=20000)
        if replay.status != 401:
            raise E2EFailure("COPIED_SESSION_COOKIE_NOT_REVOKED")
        record["session_revoked"] = "PASS"
        return record
    finally:
        context.close()


def request_password_recovery(browser, username):
    context = browser.new_context(ignore_https_errors=False)
    page = context.new_page()
    try:
        page.goto(BASE + "/auth/recover", wait_until="domcontentloaded", timeout=45000)
        user = visible_first(page, (
            'input[name="username"]',
            'input[name="email"]',
            'input[type="email"]',
            'input[autocomplete="username"]',
        ))
        guard_input(page, user)
        user.fill(username)
        password_input = page.locator('input[type="password"]').first
        if not password_input.count() or not password_input.is_visible():
            submit_auth0_form(page)
            password_input.wait_for(state="visible", timeout=20000)

        forgot = page.get_by_role("link", name=re.compile(r"forgot password|esqueceu.*senha", re.I)).first
        if not forgot.count():
            forgot = page.get_by_text(re.compile(r"forgot password|esqueceu.*senha", re.I)).first
        if not forgot.count():
            raise E2EFailure("AUTH0_FORGOT_PASSWORD_LINK_NOT_FOUND")
        forgot.click(timeout=15000)

        email = visible_first(page, (
            'input[name="email"]',
            'input[name="username"]',
            'input[type="email"]',
            'input[autocomplete="email"]',
        ))
        guard_input(page, email)
        email.fill(username)
        submit_auth0_form(page)
        confirmation = re.compile(
            r"check your email|we(?:'|’)ve sent|we (?:have )?sent|sent.{0,30}email|email.{0,30}sent|receive an email|"
            r"check.{0,20}inbox|password reset|verifique.{0,30}e-?mail|enviamos.{0,30}e-?mail",
            re.I,
        )
        page.get_by_text(confirmation).first.wait_for(state="visible", timeout=30000)
        return "PASS_RESET_REQUEST_ACCEPTED"
    except PlaywrightTimeoutError as exc:
        raise E2EFailure("PASSWORD_RECOVERY_CONFIRMATION_NOT_OBSERVED") from exc
    finally:
        context.close()


def main():
    result = {
        "source_sha": os.environ.get("GITHUB_SHA", "unknown"),
        "server_https_7043": "HOLD",
        "auditor": {},
        "administrator": {},
        "password_recovery_request": "HOLD",
        "email_delivery": "NOT_VERIFIED_BY_RUNNER",
        "password_reset_completion": "NOT_PERFORMED",
        "status": "HOLD",
    }
    process = None
    log_handle = None
    exit_code = 1
    try:
        require_environment()
        if not DLL.is_file():
            raise E2EFailure("API_BUILD_OUTPUT_MISSING")
        web_dist = ROOT / "apps" / "web" / "dist"
        if not (web_dist / "index.html").is_file():
            raise E2EFailure("REACT_BUILD_OUTPUT_MISSING")

        with tempfile.TemporaryDirectory(prefix="lotogames-auth0-e2e-") as temporary:
            temp = Path(temporary)
            cert, key, pfx = temp / "localhost.pem", temp / "localhost.key", temp / "localhost.pfx"
            pfx_password = os.urandom(24).hex()
            run_openssl((
                "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                "-keyout", key, "-out", cert, "-days", "1",
                "-subj", "/CN=localhost",
                "-addext", "subjectAltName=DNS:localhost",
                "-addext", "basicConstraints=critical,CA:TRUE",
            ))
            run_openssl((
                "pkcs12", "-export", "-out", pfx, "-inkey", key,
                "-in", cert, "-passout", "pass:" + pfx_password,
            ))

            # Trust only this short-lived localhost certificate in the disposable VM.
            # Keep normal TLS validation for the external identity provider.
            nss = Path.home() / ".pki" / "nssdb"
            nss.mkdir(parents=True, exist_ok=True)
            if not (nss / "cert9.db").exists():
                subprocess.run(["certutil", "-N", "-d", "sql:" + str(nss), "--empty-password"],
                               check=True, capture_output=True, timeout=30)
            subprocess.run(["certutil", "-A", "-d", "sql:" + str(nss), "-n",
                            "LotoGames ephemeral localhost", "-t", "C,,", "-i", str(cert)],
                           check=True, capture_output=True, timeout=30)
            os.environ["NODE_EXTRA_CA_CERTS"] = str(cert)
            app_env = os.environ.copy()
            # The API process needs only the OIDC client secret; never pass end-user
            # test credentials to the server process.
            for name in (
                "LOTO_E2E_ADMIN_USERNAME",
                "LOTO_E2E_ADMIN_PASSWORD",
                "LOTO_E2E_AUDITOR_USERNAME",
                "LOTO_E2E_AUDITOR_PASSWORD",
            ):
                app_env.pop(name, None)
            app_env.update({
                "ASPNETCORE_ENVIRONMENT": "Development",
                "ASPNETCORE_URLS": BASE,
                "ASPNETCORE_Kestrel__Certificates__Default__Path": str(pfx),
                "ASPNETCORE_Kestrel__Certificates__Default__Password": pfx_password,
                "LOTO_OIDC_WEB_ENABLED": "true",
                "LOTO_E2E_DIAGNOSTICS_ENABLED": "true",
                "LOTO_WEB_DIST": str(web_dist),
            })
            # Never connect this real-provider E2E to Neon or any persistent database.
            app_env.pop("LOTO_LAB_DB", None)
            app_env.pop("LOTO_LAB_DB_EXPECTED_HOST", None)
            log_handle = (temp / "api-private.log").open("w", encoding="utf-8")
            process = subprocess.Popen(
                ["dotnet", str(DLL), "--urls", BASE],
                cwd=APP,
                env=app_env,
                stdout=log_handle,
                stderr=subprocess.STDOUT,
            )

            tls = ssl.create_default_context(cafile=str(cert))
            ready = False
            for _ in range(45):
                if process.poll() is not None:
                    raise E2EFailure("API_PROCESS_EXITED_BEFORE_READINESS")
                try:
                    with urllib.request.urlopen(BASE + "/health", context=tls, timeout=3) as response:
                        if response.status == 200:
                            ready = True
                            break
                except Exception:
                    time.sleep(1)
            if not ready:
                raise E2EFailure("API_HTTPS_7043_READINESS_TIMEOUT")
            result["server_https_7043"] = "PASS"

            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                try:
                    result["auditor"] = verify_identity(
                        browser,
                        os.environ["LOTO_E2E_AUDITOR_USERNAME"],
                        os.environ["LOTO_E2E_AUDITOR_PASSWORD"],
                        "auditor",
                    )
                    result["administrator"] = verify_identity(
                        browser,
                        os.environ["LOTO_E2E_ADMIN_USERNAME"],
                        os.environ["LOTO_E2E_ADMIN_PASSWORD"],
                        "admin",
                    )
                    # Do not send reset email to a placeholder or unconfirmed mailbox.
                    recovery_role = os.environ.get("LOTO_E2E_RECOVERY_APPROVED_ROLE", "")
                    if recovery_role in ("admin", "auditor"):
                        binding = "LOTO_E2E_ADMIN_USERNAME" if recovery_role == "admin" else "LOTO_E2E_AUDITOR_USERNAME"
                        result["password_recovery_request"] = request_password_recovery(browser, os.environ[binding])
                    else:
                        result["password_recovery_request"] = "HOLD_MAILBOX_CONTROL_NOT_APPROVED"
                finally:
                    browser.close()
        core_roles_pass = all(
            isinstance(result.get(role), dict)
            and all(value == "PASS" for value in result[role].values())
            for role in ("auditor", "administrator")
        )
        if core_roles_pass:
            if result["password_recovery_request"] == "PASS_RESET_REQUEST_ACCEPTED":
                result["status"] = "PASS_CORE_E2E_RECOVERY_REQUEST_ACCEPTED"
            else:
                # Recovery is an independent, consent-gated operation. Do not
                # fail successful login/session/logout evidence because no mailbox
                # approval was supplied; keep recovery explicitly HOLD.
                result["status"] = "PASS_CORE_E2E_RECOVERY_HOLD"
            exit_code = 0
        else:
            result["status"] = "HOLD_AUTHENTICATION_OR_RECOVERY"
    except E2EFailure as exc:
        result["failure_code"] = str(exc)
    except Exception as exc:
        # Do not serialize exception text: it may contain callback URLs or user data.
        result["failure_type"] = type(exc).__name__
    finally:
        if process is not None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
        if log_handle is not None:
            log_handle.close()
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(result, sort_keys=True))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
