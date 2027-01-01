# ADR 0004: Keycloak (OIDC) with a backend-for-frontend; tokens never reach the browser

**Decision.** Keycloak issues tokens. The Next.js server acts as the OIDC client (`masar-web`, confidential, PKCE S256) and keeps tokens in an encrypted, `HttpOnly`, `Secure`, `SameSite=Lax` session cookie. It forwards the access token to the API server-side. The API verifies signature (JWKS), issuer, audience `masar-api` and expiry, and reads realm roles. Staff roles require MFA (`amr` contains `otp`, or `acr` 2).

**Status of this build.** API verification, roles, MFA enforcement and the realm are done and tested. The web sign-in flow (BFF routes `/auth/login`, `/auth/callback`, `/auth/logout`) is Phase 3 work; until then every public journey works without an account, which is intended (PROMPT.md rule 6).

**Theqa later.** Theqa can be added as a Keycloak identity provider without changing the API or web code, once access is granted (ADR 0008).
