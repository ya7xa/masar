# PostgreSQL 18 with pgvector (for the Phase 4 assistant) and WAL-G for continuous backups.
FROM pgvector/pgvector:pg18
ARG WALG_VERSION=v3.0.7
ADD --chmod=0755 https://github.com/wal-g/wal-g/releases/download/${WALG_VERSION}/wal-g-pg-ubuntu-22.04-amd64 /usr/local/bin/wal-g
