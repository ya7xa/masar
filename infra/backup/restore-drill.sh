#!/bin/sh
# Timed restore drill into a throwaway container. Run monthly; record the time in the runbook.
# Usage: ./restore-drill.sh   (reads the same WAL-G environment as the backup service)
set -eu
start=$(date +%s)
target=$(mktemp -d)
wal-g backup-fetch "$target" LATEST
touch "$target/recovery.signal"
echo "restore_command = 'wal-g wal-fetch %f %p'" >> "$target/postgresql.auto.conf"
pg_ctl -D "$target" -o "-p 55432" -w start
psql -p 55432 -U postgres -d masar -c "SELECT count(*) AS programmes FROM programme; SELECT max(at) AS last_audit FROM audit_event;"
pg_ctl -D "$target" -m fast stop
echo "Restore drill took $(( $(date +%s) - start )) seconds. Target: under 4 hours."
rm -rf "$target"
