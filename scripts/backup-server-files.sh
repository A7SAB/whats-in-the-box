#!/bin/sh
# Saves the files that live outside the database: .env, secrets/ and certs/, plus the
# certificate authority that your devices trust. Encrypted with a passphrase you choose.
# With this file and a full backup you can rebuild the server on another machine.
set -eu
cd "$(dirname "$0")/.."
folder="$(sed -n 's/^BACKUP_PATH=//p' .env)"
folder="${folder:-./backups}"
target="$folder/server-files-$(date +%Y%m%d-%H%M%S).tar.enc"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
chmod 700 "$work"
cp -R .env secrets certs "$work/"
[ ! -f docker-compose.override.yml ] || cp docker-compose.override.yml "$work/"
docker compose cp proxy:/data/caddy/pki "$work/caddy-pki" >/dev/null 2>&1 || rm -rf "$work/caddy-pki"
if [ "${1:-}" = "--passphrase-stdin" ]; then
    set -- -pass stdin
else
    set --
fi
# The passphrase goes from the terminal (or a pipe) straight to openssl, never into a command line.
tar -C "$work" -cf "$work.tar" .
trap 'rm -rf "$work" "$work.tar"' EXIT
openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -salt -in "$work.tar" -out "$target" "$@"
chmod 640 "$target"
echo "Saved $target"
echo "To open it:  openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in FILE | tar -x"
