# Runbook: personal data breach

This is an engineering checklist, not legal advice. The notification duty and timing under Oman's PDPL must be confirmed by counsel (see `docs/privacy/legal-questions.md`) and written into this page before launch.

1. **Contain** (first hour): revoke exposed credentials and sessions (Keycloak: sign out all sessions; rotate DB passwords and `.env` secrets), block the path of attack, preserve logs (copy Loki, Caddy and audit data before rotation).
2. **Assess**: which data (email, business profile answers, plans, reminders), how many people, since when. Use `audit_event` and Keycloak events.
3. **Decide and notify**: owner + counsel decide on notifying the regulator and affected people within the legal deadline. Record the decision and time.
4. **Fix and learn**: fix the cause, add a test, write a blameless review within 5 working days.

Contacts: owner ______ · counsel ______ · hosting provider ______
