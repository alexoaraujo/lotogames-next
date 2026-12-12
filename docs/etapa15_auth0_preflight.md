# Etapa 15 — Auth0 Development preflight
Scope: public discovery and exact non-secret bindings only. No token exchange, login, callback, session, logout or recovery is certified.
Run locally with the four LOTO_OIDC variables configured:
`python tools/auth0_development_preflight.py`
The script checks exact issuer and endpoints, S256, code and RS256; refuses redirects. Unit tests use fixtures and run in existing disposable CI. No credentials are read or sent.
Next: implement web OIDC with locked dependencies, explicit synthetic subject mapping, secure cookies and CSRF, then protected Development E2E. Preserve Preview and Production HOLD.
