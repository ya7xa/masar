# Record of processing (draft for counsel review)

| Activity | Data | People | Basis (to confirm) | Retention | Processors | Location |
|---|---|---|---|---|---|---|
| Guided start and plan (guest) | Answers | Visitors | None needed: stays in the browser | Until the visitor clears it | — | Visitor's device |
| Accounts | Email, subject ID, locale | Signed-in users | Contract / consent | Until deletion | Keycloak (self-hosted) | Server in Oman |
| Saved plans and profile | Business answers, plan progress | Signed-in users | Contract | Until deletion | — | Server in Oman |
| Reminder emails | Email, reminder title and date | Signed-in users who consented | Consent | Until deletion | SMTP provider (to choose) | TBC |
| Audit log | Subject ID, action, time | Users and staff | Legitimate interest / legal obligation | Indefinite (append-only; confirm) | — | Server in Oman |
| Backups | Everything above | All | Same as source | 14 days of full backups + WAL | Object storage (to choose) | Must be in Oman (to confirm) |
| Logs and metrics | IP (rate limiting, Caddy logs), paths | Visitors | Legitimate interest (security) | 30 days (to configure in Loki) | — | Server in Oman |

Retention jobs beyond Keycloak's 90-day event expiry are not yet implemented (Phase 5).
