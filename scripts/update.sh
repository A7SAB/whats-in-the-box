#!/bin/sh
# Update to the version in this folder: back up, rebuild, migrate, restart.
set -eu
cd "$(dirname "$0")/.."
./inventoryctl backup create
docker compose build --pull
docker compose pull db proxy
docker compose up -d
docker compose ps
