#!/bin/sh
# Runs once, on an empty data directory. Creates the schema owner (migrations) and the
# runtime role (the API and worker), plus extensions that need a superuser.
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<SQL
CREATE ROLE masar_owner LOGIN PASSWORD '${MASAR_OWNER_PASSWORD}';
CREATE ROLE masar_app LOGIN PASSWORD '${MASAR_APP_PASSWORD}';
ALTER DATABASE ${POSTGRES_DB} OWNER TO masar_owner;
ALTER SCHEMA public OWNER TO masar_owner;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS vector;
CREATE DATABASE keycloak;
CREATE ROLE keycloak LOGIN PASSWORD '${KEYCLOAK_DB_PASSWORD}';
ALTER DATABASE keycloak OWNER TO keycloak;
SQL
