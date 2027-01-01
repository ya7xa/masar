# Runbook: account deletion

`DELETE /api/v1/me` removes the user row and, by cascade, business profile, plans, reminders, notifications, consents and idempotency keys. The audit log keeps an event with the opaque subject ID only (no email).

The identity record in Keycloak must also be removed. Until the web app's BFF does this automatically (Phase 3), an admin deletes the user in Keycloak within 7 days, guided by the `me.delete` audit events:

```sql
SELECT at, actor_sub FROM audit_event WHERE action = 'me.delete' AND at > now() - interval '7 days';
```
