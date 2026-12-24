#!/bin/sh
# Prepares a new installation: settings, secrets and folders. Safe to run again;
# it never overwrites anything that exists.
set -eu
cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
    cp .env.example .env
    if [ -t 0 ]; then
        printf 'Name or IP address people will type (inventory.lan): '
        read -r host
        case "$host" in
            "") ;;
            *[!A-Za-z0-9.-]*) echo "Use only letters, numbers, dots and dashes, without https://" >&2; rm .env; exit 1 ;;
            *) sed -i "s/^SITE_HOST=.*/SITE_HOST=$host/" .env ;;
        esac
    fi
    echo "Created .env"
fi

# The folder is closed to other users of this server. The files inside are readable
# because each container reads them under its own, different user number.
mkdir -p secrets certs
chmod 700 secrets
for name in db_admin_password db_password django_secret_key field_encryption_key; do
    if [ ! -s "secrets/$name" ]; then
        head -c 48 /dev/urandom | base64 | tr -d '\n/+=' > "secrets/$name"
        chmod 444 "secrets/$name"
        echo "Created secrets/$name"
    fi
done

# The mail password is yours to fill in, so it starts empty.
if [ ! -e secrets/mail_password ]; then
    : > secrets/mail_password
    chmod 444 secrets/mail_password
fi
# The mail container runs only when a mail server is set.
if grep -q '^MAIL_HOST=..*' .env; then profiles=email; else profiles=""; fi
if grep -q '^COMPOSE_PROFILES=' .env; then
    sed -i "s/^COMPOSE_PROFILES=.*/COMPOSE_PROFILES=$profiles/" .env
else
    echo "COMPOSE_PROFILES=$profiles" >> .env
fi

backup_path="$(sed -n 's/^BACKUP_PATH=//p' .env)"
backup_path="${backup_path:-./backups}"
mkdir -p "$backup_path"
if ! chown 10001:10001 "$backup_path" 2>/dev/null; then
    echo "Run this so that backups can be written:  sudo chown 10001:10001 $backup_path" >&2
fi
chmod 750 "$backup_path" 2>/dev/null || true
echo "Ready. Next: docker compose up -d --build"
echo "Then create your own administrator account (there is no default one):"
echo "  ./inventoryctl create-admin yourname"
