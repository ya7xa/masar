# Runbook: backups and restore

**Targets:** lose at most 15 minutes of data (RPO), restore within 4 hours (RTO).

**How:** PostgreSQL archives every WAL segment with WAL-G to encrypted object storage on separate infrastructure (`archive_timeout=300` caps the gap at 5 minutes). A nightly full backup runs at 02:30 Muscat time and keeps 14. Backup success is pushed to Prometheus; `BackupMissing` and `WalArchivingFailing` page on-call.

## Monthly restore drill (required)
1. On a spare machine with the same `.env` backup variables: `infra/backup/restore-drill.sh`.
2. Record the elapsed time and the latest `audit_event.at` in the table below. If the time exceeds 4 hours, raise it as an incident.

| Date | Duration | Latest data restored | By |
|---|---|---|---|
| _not yet run_ | | | |

## Full restore after losing the server
1. Provision a new server (deploy runbook steps 1–3).
2. Start only `db` with an empty volume, stop it, run `wal-g backup-fetch <datadir> LATEST`, add `recovery.signal` and `restore_command = 'wal-g wal-fetch %f %p'`, start it, wait for recovery to finish.
3. Start the rest of the stack. Check row counts and the latest audit timestamp.
4. Keycloak's data lives in the same PostgreSQL cluster, so users and roles are restored too.
