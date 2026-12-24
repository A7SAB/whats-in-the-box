#!/bin/sh
# Puts back what backup-server-files.sh saved. Run it in a fresh copy of the application
# folder, before the first "docker compose up".
#   ./scripts/restore-server-files.sh FILE [--passphrase-stdin]
set -eu
cd "$(dirname "$0")/.."
file="${1:?Say which file: ./scripts/restore-server-files.sh server-files-....tar.enc}"
if [ -n "$(docker compose ps -q 2>/dev/null)" ]; then
    echo "The application is running here. Stop it first with: docker compose down" >&2
    exit 1
fi
if [ -d secrets ]; then
    echo "There is already a secrets/ folder here. Move it away first, so that nothing is lost." >&2
    exit 1
fi
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
chmod 700 "$work"
if [ "${2:-}" = "--passphrase-stdin" ]; then set -- -pass stdin; else set --; fi
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in "$file" -out "$work/files.tar" "$@" || {
    echo "The passphrase is wrong, or the file is damaged. Nothing was changed." >&2
    exit 1
}
mkdir "$work/files"
tar -C "$work/files" -xf "$work/files.tar"
cp -R "$work/files/.env" "$work/files/secrets" .
mkdir -p certs
cp -R "$work/files/certs/." certs/
[ ! -f "$work/files/docker-compose.override.yml" ] || cp "$work/files/docker-compose.override.yml" .
./scripts/setup.sh </dev/null
if [ -d "$work/files/caddy-pki" ]; then
    # Before the first start, so that devices which trust the old server trust this one too.
    docker compose up --no-start --no-deps proxy >/dev/null 2>&1
    docker compose cp "$work/files/caddy-pki/." proxy:/data/caddy/pki >/dev/null 2>&1
    echo "Kept the certificate authority: devices don't need a new certificate."
fi
echo "Next: docker compose up -d --build, then restore a backup with ./inventoryctl restore"
