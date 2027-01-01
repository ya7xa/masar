# Runbook: alerts

### SiteDown
Check `docker compose ps`; `docker compose logs --tail=200 web caddy`. Restart the unhealthy service. If a deploy just happened, redeploy the previous digests.

### HighErrorRate
`docker compose logs api | grep '"status": 5'` and the Grafana API dashboard. Database full or unreachable? Check `db` health and disk. Roll back a recent deploy if errors started with it.

### SlowApi
Grafana: which route? PostgreSQL slow queries are logged over 500 ms (`docker compose logs db`). Check CPU and memory limits.

### DiskFilling
Usually WAL piling up because archiving fails (see below), or logs. `docker system df`; prune old images; never delete files in the PostgreSQL data directory.

### CertificateExpiring
Caddy renews automatically. Check `docker compose logs caddy` for ACME errors and that ports 80/443 are reachable.

### BackupMissing
`docker compose logs backup`. Run `wal-g backup-push` by hand inside the `backup` container. Check storage credentials and space.

### WalArchivingFailing
Recovery point is at risk and WAL will fill the disk. Check storage reachability and credentials from the `db` container: `wal-g st ls`.

### WorkerStalled / NotificationsFailing
`docker compose logs worker`. For email failures check SMTP credentials. Failed notifications stop after 5 attempts; they can be reset to `pending` after the fix.

### UnmatchedRequests
Likely scanning. Check Caddy logs for the source; consider upstream blocking.
