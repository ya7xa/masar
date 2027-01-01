# Runbook: the single server, and how to grow past it

**Known single point of failure:** everything runs on one server. If it fails, the site is down until it is rebuilt from backups (RTO 4 hours).

## Step 1: standby database (when downtime becomes unacceptable)
1. Second server in a different facility in Oman, same Compose files with only `db`.
2. Stream replication from the primary (`primary_conninfo`, replication slot), keep WAL-G archiving on the primary.
3. Failover: promote the standby (`pg_ctl promote`), point `MASAR_DATABASE_URL` at it, restart `api` and `worker`.

## Step 2: second app server
Run `web`, `api` and `worker` on both servers behind a load balancer; Valkey moves to one place (or use a managed instance) so rate limits stay shared. The worker already uses `SKIP LOCKED`, so two workers are safe.

## Step 3: beyond
See ADR 0001 for the measurements that would justify Kubernetes or more services.
