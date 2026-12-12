# Etapa 15 — Auth0 real browser E2E (Development)

## Safety boundary

The real-provider test runs only after a commit reaches the protected `development` branch. The workflow uses the GitHub Environment `Development`; its existing reviewer, wait-timer and branch restrictions remain authoritative. No secret is made available to pull-request jobs.

The runner is an ephemeral `ubuntu-24.04` VM. It builds .NET 10 and React, creates a one-day self-signed certificate for loopback HTTPS, starts the API at `https://localhost:7043`, and launches Chromium. The API is forced into fixture mode: `LOTO_LAB_DB` and `LOTO_LAB_DB_EXPECTED_HOST` are removed. No Neon database, persistent data, deployment or Production environment is used.

The ephemeral localhost certificate is trusted using NSS and NODE_EXTRA_CA_CERTS; external Auth0 TLS verification remains enabled. The browser checks the exact tenant origin and form destination before filling credentials. The browser test does not save screenshots, traces, cookies, tokens, callback query strings, credentials or application logs. Only sanitized pass/fail results and SHA256 checksums are uploaded for seven days.

## Development environment bindings

Existing variables/secrets are reused:
- Variables: `LOTO_OIDC_AUTHORITY`, `LOTO_OIDC_ISSUER`, `LOTO_OIDC_AUDIENCE`, `LOTO_OIDC_CLIENT_ID`.
- Secret: `LOTO_OIDC_CLIENT_SECRET`.

Add these variables to the `Development` environment:
- `LOTO_OIDC_AUDITOR_SUB` = `auth0|6b1c4609c946aee606ca0633` (the supplied `teste@teste.com` account).
- `LOTO_OIDC_ADMIN_SUB` = `auth0|6b1cb1801528dde4dc8bc38f` (the supplied `alexoaraujo@gmail.com` account).
- `LOTO_AUTH0_E2E_APPROVED_SHA` = exact SHA of the commit on `development` that is explicitly approved for this real E2E run. Set this after the PR merge, not to the feature-branch SHA.

Add these secrets to the `Development` environment:
- `LOTO_E2E_AUDITOR_USERNAME` and `LOTO_E2E_AUDITOR_PASSWORD` for `teste@teste.com`.
- `LOTO_E2E_ADMIN_USERNAME` and `LOTO_E2E_ADMIN_PASSWORD` for the separate administrator test account.

The supplied administrator profile currently reports `email_verified=false`. Confirm that the mailbox is controlled and complete Auth0 email verification before treating password-recovery email delivery as validated. The browser runner can confirm only that Auth0 accepted the reset request; it cannot prove inbox delivery.

Do not paste passwords into chat, source files, PR comments or command-line arguments. Use GitHub Environment secrets or the GitHub CLI secret prompt.

## Auth0 application allowlist

Before the live run, confirm these URLs in the Auth0 Regular Web Application settings for the Development client:
- Allowed Callback URLs: `https://localhost:7043/callback`
- Allowed Logout URLs: `https://localhost:7043/`

The server handles the OIDC callback at `/callback`; logout uses the fixed root return URL. Do not add a wildcard callback or wildcard logout URL. The frontend and API are served from the same local origin during this isolated test.

## What the browser E2E proves

For both identities:
1. Real Auth0 Universal Login with Authorization Code + PKCE.
2. Real redirect to `https://localhost:7043/callback` and server-side ID Token validation.
3. Session creation and `/auth/session` role readback.
4. Secure, HttpOnly, SameSite and scoped session/CSRF cookies.
5. Cookie-authenticated catalog read.
6. Role-specific authorization: reader access, own-role access, and HTTP 403 for the opposite role.
7. CSRF-protected logout, Auth0 logout redirect and HTTP 401 after session revocation.

The role probes under `/auth/e2e/role/*` are registered only when `LOTO_E2E_DIAGNOSTICS_ENABLED=true`. They explicitly authenticate the web cookie scheme and do not change the Bearer-only API scheme.

## Password recovery boundary

Only after confirming control of the corresponding mailbox, set the optional Development variable `LOTO_E2E_RECOVERY_APPROVED_ROLE` to `admin` or `auditor`. An absent or invalid value leaves the recovery gate HOLD while allowing the two login/session/logout tests to execute. Never send recovery requests to a placeholder address or an unowned mailbox. A successful request alone does not certify email delivery or password reset.

The browser opens `/auth/recover`, follows Auth0's native forgot-password flow and checks that Auth0 displays its reset-request confirmation. This proves the request was accepted by the hosted flow. The runner cannot prove inbox delivery or click a mailbox reset link; those remain a manual confirmation, and the password is not changed by the test.

## Execution gate

The workflow is manual-only (`workflow_dispatch`) and the job condition requires `refs/heads/development`. It cannot run from a pull-request event or from an automatic push. This avoids a premature run before the exact merge SHA is approved. Use manual dispatch after the protected merge:
1. Confirm the Development environment still permits only the intended `development` branch and retains its required protection.
2. After the PR is merged, read the exact resulting `development` SHA and set `LOTO_AUTH0_E2E_APPROVED_SHA` to that SHA.
3. Ensure the variables and secrets above are present in the Development environment.
4. Ensure the workflow filename is registered on the default branch through the separate reviewed registration PR #7 (it must not access any secrets there).
5. From Actions, select **LotoGames Auth0 real browser E2E (Development only)**, choose branch `development`, and run the workflow.
6. Approve the protected GitHub Actions environment deployment when prompted.

If any binding is missing or the SHA differs, the workflow fails closed before checkout/build/login. No environment protection is weakened by this workflow.
