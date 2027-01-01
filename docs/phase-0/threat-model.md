# Threat model (STRIDE, v1)

**Assets:** published facts (integrity is the product), personal data of signed-in users (email, business profile, plans, reminders), staff accounts, backups.
**Trust boundaries:** internet → Caddy → web (Next.js) → API → PostgreSQL/Valkey; Keycloak; backup storage.

| Threat | Example | Mitigation in this build | Residual / next |
|---|---|---|---|
| Spoofing | Forged JWT | RS256/ES256 only, issuer + audience + expiry checked, keys from JWKS, unknown `kid` rejected (tests) | Rotate Keycloak keys yearly |
| Spoofing | Site mistaken for government | Banner + footer on every page in both languages; no emblems or ministry logos | Legal review of name and domain |
| Tampering | Editor publishes a wrong loan limit | Draft → review → publish; reviewer ≠ author (API + DB CHECK); both languages and a source required; version snapshots | Human review of all seed content before launch |
| Tampering | Attacker edits audit history | Append-only trigger + no UPDATE/DELETE grant for runtime role | Ship logs off-box (Loki) |
| Tampering | Rule injection / code execution | Rules are schema-validated data; allow-listed fields and operators; no eval | — |
| Tampering | SQL / tsquery injection in search | Bound parameters; search words reduced to letters/digits before `to_tsquery` (test) | — |
| Repudiation | "I didn't publish that" | App audit log: plan create/delete, consent, export, account delete, content create/edit/submit/reject/publish/archive. Keycloak records sign-ins, failed sign-ins and role changes (login and admin events, 90 days) | Ship both logs off-box |
| Information disclosure | IDOR on saved plans / reminders | Ownership checked on every object; same 404 for missing and not-yours (tests) | — |
| Information disclosure | Tokens stolen from browser | Browser never holds tokens (BFF, ADR 0004); strict CSP with nonces; no third-party scripts | Build the BFF login in Phase 3 |
| Information disclosure | PII in logs/metrics | Access log records path only (no query strings or bodies); metrics use route templates (test) | Log review before launch |
| Information disclosure | Data leaves Oman | Single server in Oman; backups to storage in-country (to confirm); AI off until legal advice | See legal questions |
| Denial of service | Request floods | Per-IP rate limit (Valkey), 64 KB body limit, resource limits per container | Upstream DDoS protection |
| Elevation of privilege | Staff account takeover | MFA required for editor/reviewer/admin (checked from token `amr`/`acr`); brute-force protection in realm; admin console not exposed | Hardware keys for admins |
| Elevation of privilege | Container escape | Non-root users, read-only root FS, `no-new-privileges`, all capabilities dropped, private networks | Host hardening (CIS) |
