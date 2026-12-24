# Security configuration

## Before going live

- [ ] The address under Settings is the real one and the certificate is installed, so nobody learns to click through warnings.
- [ ] Every administrator uses two-step sign-in, and Settings requires it.
- [ ] `BIND_ADDRESS` is the server's LAN or VPN address, not `0.0.0.0`, if it has more than one network.
- [ ] `ALLOWED_NETWORKS` lists only your own networks.
- [ ] Backups go to another disk, and `secrets/` is saved somewhere safe.
- [ ] The addresses in the audit log are real (see below).
- [ ] The server gets its own operating system and Docker updates.

## Secrets

`scripts/setup.sh` generates four random secrets, and an empty file for the mail password, in `secrets/`. That folder is open to its owner only. They are mounted as files, so they don't appear in `docker inspect` or in the logs. The application won't start if one is missing.

To change `django_secret_key`, replace the file and run `docker compose up -d --force-recreate`. Everyone is signed out and unused recovery codes stop working. Changing `field_encryption_key` means that people with two-step sign-in must have it reset. For the database password:

```
docker compose exec db psql -U postgres -c "\password inventory"
```

Then write the same password to `secrets/db_password` and recreate the containers.

## Remote access

**Use a VPN.** WireGuard, Tailscale or your firewall's own VPN all work. Put the VPN's range in `ALLOWED_NETWORKS`, for example `private_ranges 100.64.0.0/10`, and don't forward ports 80 or 443 on the router.

If a VPN is impossible and the site must be reachable from the internet, treat it as a separate project: allow only fixed addresses in `ALLOWED_NETWORKS`, require two-step sign-in for everyone, use a publicly trusted certificate, and put a gateway in front that limits request rates and asks for its own sign-in. Sign-in attempts are rate-limited by the application, but general traffic isn't.

## Check that addresses are real

Sign in from another computer, then look at that sign-in in the audit log. It should show that computer's address. If it shows an address starting with `172.`, Docker is replacing it, which happens with rootless Docker, some IPv6 setups and Docker Desktop. **`ALLOWED_NETWORKS` can't tell people apart then**, so use the server's own firewall instead.

Docker opens ports past `ufw`. Limit access with `BIND_ADDRESS`, `ALLOWED_NETWORKS` or rules in the `DOCKER-USER` chain.

## Scanning without an account

The QR code on a shelf or box opens a read-only page with names and quantities. The one on an item shows what it is and where it belongs, without names of people, serial number or notes. Neither needs a sign-in, so treat a label like a list taped to the shelf: whoever can photograph it and is on your network can read it. Don't post photos of labels. Under Settings you can require an account for looking as well. The network filter applies either way.

## Remembered phones

People can stay signed in on their own phone. Such a phone can search, put, take and check, see what its account may see about who has what, and, unless the account is View Only, add items and change quantities. Users, settings, exports, editing, deleting, backups and the audit log ask for the password, and for the two-step code if it is on. Set the days to 0 in Settings to turn this off.

## Who may see who has what

Names and reasons are hidden from people without “See who has what”, on every page and in reports. The audit log has them too, so give “View the audit log” only to people who may know. Whoever gives something to a person keeps seeing that name.

## Updates and scanning

Run `./scripts/security-check.sh` before each update and at least monthly. It runs the linter, a code scan, a check of the Python packages and a scan of the container images. `.github/workflows/checks.yml` does the same weekly, together with all tests, if you keep the code on GitHub. `./scripts/lock-deps.sh` fetches newer packages.

Reviewed exceptions are listed, with the reason, in `scripts/security-check.sh`. Remove each one when a fix is released.

## If something looks wrong

1. `docker compose stop proxy` takes the site offline and keeps everything else as it is.
2. Read the audit log: `./inventoryctl` still works, and `docker compose logs` has the rest.
3. Deactivate the account: `./inventoryctl user deactivate NAME`. This also ends its sessions and phones.
4. Replace the secrets, and restore a backup from before the problem if data was changed.
