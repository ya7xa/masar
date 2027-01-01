#!/bin/sh
# Nightly full base backup with WAL-G (WAL is archived continuously by PostgreSQL itself),
# then prune to 14 full backups. Reports success to the Pushgateway so a missed backup alerts.
set -eu
while true; do
  now=$(date -u +%H%M)
  if [ "$now" = "2230" ]; then   # 02:30 Asia/Muscat
    if wal-g backup-push /var/lib/postgresql/18/docker && wal-g delete retain FULL 14 --confirm; then
      printf 'masar_backup_last_success_timestamp %s\n' "$(date +%s)" \
        | curl -s --data-binary @- "$PUSHGATEWAY_URL/metrics/job/pg_backup" || true
    fi
    sleep 70
  fi
  sleep 30
done
