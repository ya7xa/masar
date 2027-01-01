# ADR 0005: A PostgreSQL-backed worker instead of a job queue library

**Decision.** v1 background work is two jobs: queue due reminders and send pending emails. `app/worker.py` runs a 60-second loop using `SELECT … FOR UPDATE SKIP LOCKED` on an outbox table (`notification`), so several workers can run safely. Emails require a recorded `reminder_emails` consent.

**Why not Procrastinate (as the prompt suggested)?** Two periodic jobs do not justify a framework and its schema. **Revisit** when there are more than ~5 job types, or jobs need retries with backoff per type, scheduling by user, or priorities: adopt Procrastinate then (it keeps the PostgreSQL-only property).
