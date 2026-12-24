#!/bin/sh
# Update to the version in this folder: back up, rebuild, migrate, restart.
set -eu
cd "$(dirname "$0")/.."
./scripts/setup.sh </dev/null   # adds whatever this version needs, and overwrites nothing
./inventoryctl backup create
docker compose build --pull
docker compose pull db proxy
docker compose up -d
docker compose restart proxy   # picks up changes to docker/Caddyfile
docker compose ps
