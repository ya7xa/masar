# Runbook: first install and deploys

## First install (one Linux server in Oman)
1. Harden the host: SSH keys only, firewall allows 22 (restricted), 80, 443; automatic security updates; Docker Engine with the Compose plugin.
2. `git clone` to `/opt/masar`, then `cp .env.example infra/compose/.env` and fill every value (`openssl rand -base64 32` for passwords; `openssl rand -hex 32` for `WALG_LIBSODIUM_KEY`). Store the backup key offline as well: without it backups cannot be restored.
3. Point DNS for `SITE_DOMAIN` and `AUTH_DOMAIN` at the server.
4. Edit `infra/keycloak/realm-masar.json`: replace `CHANGE-ME-SITE-DOMAIN` in the redirect URIs. Edit `infra/monitoring/prometheus.yml` (`SITE_DOMAIN`) and `alertmanager.yml` (email).
5. `cd infra/compose && docker compose -f compose.yaml -f compose.prod.yaml up -d`.
6. Keycloak admin console is not public. Open it with an SSH tunnel: `ssh -L 8080:localhost:8080 …` then `docker compose exec keycloak …` or publish 127.0.0.1:8080 temporarily. Create staff users, add them to `staff-*` groups, and require OTP for each.
7. Check: site loads in both languages; `/api/v1/programmes` returns data; Grafana shows the API; a test alert reaches the on-call email.

## Regular deploys
Run the **Deploy** GitHub workflow with the two image digests from the CI summary. It verifies signatures, then runs `infra/deploy/deploy.sh` on the server, which migrates, switches images, checks health for up to 150 seconds and rolls back automatically on failure.

## Migrations
Always expand then contract: add columns/tables in one release, switch code, remove old columns in a later release. A migration must never break the previous application version, because rollback does not reverse migrations.
