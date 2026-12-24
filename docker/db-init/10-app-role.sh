#!/bin/sh
# Runs once, when the database is first created. The application gets its own
# role, which owns its database but is not a superuser.
set -eu
APP_PASSWORD="$(cat /run/secrets/db_password)"
export APP_PASSWORD
# The password goes in through the environment, so it never appears in a process list.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<'SQL'
\getenv app_password APP_PASSWORD
SET log_statement = 'none';
SET log_min_error_statement = 'panic';
CREATE ROLE inventory LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'app_password';
CREATE DATABASE inventory OWNER inventory;
REVOKE ALL ON DATABASE inventory FROM PUBLIC;
REVOKE ALL ON DATABASE postgres FROM PUBLIC;
SQL
