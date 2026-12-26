# Secure the server

[Wiki](../README.md) › Run the server

The application is careful by default. A few things only you can do, because they depend on your network and your people. Go through this page once before other people start to use the inventory, and again once a year.

[Security architecture](../reference/security.md) explains what the application does by itself, and why.

## The list

| | What | Why | Where |
| --- | --- | --- | --- |
| ☐ | The address is final, and the certificate is installed on the devices | Nobody gets used to clicking warnings away | [Address and certificate](address-and-certificate.md) |
| ☐ | Every administrator uses two-step sign-in, and the settings require it | An administrator can do everything. A password alone can be stolen | [Settings](../administration/settings.md#signing-in) |
| ☐ | Each person has their own account, with the smallest role that is enough | The history is then true | [Users and roles](../administration/users-and-roles.md) |
| ☐ | `ALLOWED_NETWORKS` has only your own networks | Others don't even get an answer | [Below](#limit-who-can-connect) |
| ☐ | Backups go to another disk | A broken disk, or somebody who encrypts it, doesn't take both | [Maintain the server](maintenance.md#put-backups-on-another-disk) |
| ☐ | The server's own files are saved somewhere else | You can build the server again | [Maintain the server](maintenance.md#save-the-servers-own-files) |
| ☐ | The audit log shows real addresses | Otherwise the filter for networks has no effect | [Below](#check-that-addresses-are-real) |
| ☐ | The operating system gets its updates | Most break-ins use holes that were closed long ago | `sudo apt install unattended-upgrades` |
| ☐ | You decided whether labels can be read without an account | The default allows it, inside your network | [How QR labels work](../concepts/qr-labels.md#what-a-stranger-can-see) |

## Limit who can connect

Two lines in `.env` decide this:

| Line | Default | Meaning |
| --- | --- | --- |
| `BIND_ADDRESS` | `0.0.0.0` | On which network connection the server listens. `0.0.0.0` means all. If the server is in several networks, type its address in the right one |
| `ALLOWED_NETWORKS` | `private_ranges` | Who gets an answer. `private_ranges` stands for the internal ranges 10.x, 172.16 to 172.31, and 192.168.x |

To allow only the office network and a VPN, for example:

```
ALLOWED_NETWORKS=192.168.10.0/24 100.64.0.0/10
```

Then run `docker compose up -d`. A device from elsewhere gets no answer at all, not even a message.

> [!WARNING]
> **The firewall `ufw` doesn't protect these ports.** Docker opens them in a way that goes past it. A rule such as `ufw deny 443` looks right, and has no effect. Use the two lines above, or a firewall in front of the server.

## Check that addresses are real

The filter only works if the server sees where a device really comes from. In some setups, Docker replaces the address.

1. Sign in from another computer.
2. In the audit log, look at this sign-in.

If it shows the address of that computer, everything is fine. If it shows an address that starts with `172.`, all devices look the same to the server. This happens with rootless Docker, with Docker Desktop, and in some networks with IPv6.

> [!CAUTION]
> In that case `ALLOWED_NETWORKS` lets **everybody** in who can reach the server, because the address from Docker is a private one. Use a firewall in front of the server. The protection against guessing passwords also counts all devices as one, so after 25 wrong attempts by anybody, nobody can sign in for 15 minutes.

## Access from outside

**Use a VPN.** WireGuard, Tailscale, or the VPN of your firewall all work. People at home are then inside your network. Add the range of the VPN to `ALLOWED_NETWORKS` if it isn't private, and don't forward ports 80 or 443 in your router.

> [!CAUTION]
> Don't open the inventory to the internet. It was made for an internal network. The number of attempts to sign in is limited, but the number of other requests isn't.

If it really has to be on the internet, treat it as a project of its own, with somebody who knows the subject. At least: only fixed addresses in `ALLOWED_NETWORKS`, two-step sign-in for everybody, looking without an account turned off, a certificate from a public authority, and a gateway in front that limits requests and asks for a sign-in of its own.

## Look for known problems

```
./scripts/security-check.sh
```

This checks the program itself, its libraries, and the images of the containers against public lists of known problems. It needs the internet, Python, and some minutes. At the end it says “All checks passed.”, or lists what it found.

If it finds something, look whether there is a [new version](update.md). The images of the database and the proxy are built on your server too, and get their corrections with `./scripts/update.sh`, also when the version of the inventory is the same.

> [!NOTE]
> The check looks at the images as they are on your server. If it reports something in `branch-inventory-db` or `branch-inventory-proxy`, run `./scripts/update.sh` first, and check again. What is left then needs a new version of the inventory.

## Change a secret

The folder `secrets/` has the keys of the application. Normally you never touch them. Change one if somebody may have seen it.

| File | What it protects | What happens when you change it |
| --- | --- | --- |
| `django_secret_key` | Sessions and recovery codes | Everybody is signed out. Unused recovery codes stop working |
| `field_encryption_key` | The keys for two-step sign-in | Everybody with two-step sign-in has to set it up again. An administrator turns it off for them first |
| `db_password` | The account of the application in the database | See below |
| `db_admin_password` | The administrator of the database | It is only used when the database is made for the first time |

For the first two: write a new random value, and start the containers again.

```
sudo sh -c 'openssl rand -base64 48 | tr -d "\n/+=" > secrets/django_secret_key'
docker compose up -d --force-recreate
```

For `db_password`, the database has to know the new one too. This asks for it twice:

```
docker compose exec db psql -U postgres -c "\password inventory"
sudo nano secrets/db_password
docker compose up -d --force-recreate
```

Afterwards, [save the server's own files](maintenance.md#save-the-servers-own-files) again.

## If you think that somebody broke in

1. **Take the site offline**, without losing any traces:

    ```
    docker compose stop proxy
    ```

    Everything else keeps running, and `./inventoryctl` still works.
2. **Look at what happened.** Open the logs with `docker compose logs`. Start the proxy again for a moment to read the audit log in the browser, if you can do that from a safe network.
3. **Close the account:**

    ```
    ./inventoryctl user deactivate NAME
    ```

    This ends its sessions, and signs out its phones.
4. **Change the secrets**, as above, if somebody could read files on the server.
5. **Restore a backup** from before the problem, if data was changed. Save the present state first, because it shows what was done.
6. **Start the proxy again:** `docker compose start proxy`.

Did you find a weakness in the application itself? Please report it [privately](../../SECURITY.md).
