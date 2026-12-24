# Deploying on Proxmox, or any other server

On Proxmox, use a **virtual machine**. Its makers advise against Docker on the Proxmox host itself or inside an LXC container. On any other Debian or Ubuntu server, start at step 2.

## 1. Create the VM

| Setting | Value |
| --- | --- |
| System | Debian 13, “SSH server” and “standard system utilities” only |
| CPU | 2 cores, type `host` |
| Memory | 4 GB (2 GB is the minimum) |
| Disk | 32 GB; more if you will add many photos |
| Second disk | Optional, for backups, on another storage than the first |
| Network | Bridge `vmbr0`, or the VLAN that your users and phones can reach |
| Options | Start at boot: yes. QEMU Guest Agent: yes, then `apt install qemu-guest-agent` in the VM |

Give the VM a fixed IP address, and point a DNS name at it: see [Names instead of IP addresses](network.md). Its clock must be right, or two-step sign-in codes are refused; `timedatectl` should say “synchronized: yes”.

## 2. Install Docker

Follow Docker's own instructions for [Debian](https://docs.docker.com/engine/install/debian/) or [Ubuntu](https://docs.docker.com/engine/install/ubuntu/). Then check:

```
docker compose version      # 2.24 or newer
sudo apt install git
```

Run the next steps as root, or as a user in the `docker` group. That group has the same power as root, so add only administrators.

## 3. Get the code

A private repository needs a key. Make one on the server, and add it to the repository as a **read-only** deploy key (GitHub: Settings, Deploy keys):

```
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N ""
cat ~/.ssh/id_ed25519.pub
```

```
sudo mkdir -p /opt/whats-in-the-box && sudo chown "$USER" /opt/whats-in-the-box
git clone git@github.com:A7SAB/whats-in-the-box.git /opt/whats-in-the-box
cd /opt/whats-in-the-box
```

## 4. Start it

```
./scripts/setup.sh                          # asks for the name people will type
nano .env                                   # check TIME_ZONE, BACKUP_PATH, ALLOWED_NETWORKS
docker compose up -d --build                # a few minutes the first time
docker compose ps                           # everything should say healthy
./inventoryctl create-admin yourname        # there is no default account
```

Then open `https://` followed by the name. Installing the certificate on devices is in the [README](../README.md#certificate).

## 5. Backups

- Point `BACKUP_PATH` at the second disk or a network share, and run `sudo chown 10001:10001` on that folder.
- Run `./scripts/backup-server-files.sh` once, and keep that file and its passphrase somewhere else.
- A Proxmox backup of the whole VM is a good addition. It doesn't replace the application's own backups, which are the ones you can restore in parts or on another server.

## Update

```
cd /opt/whats-in-the-box
git pull
./scripts/update.sh
```

`update.sh` makes a full backup before it changes anything. Your `.env`, secrets, certificates and data aren't part of the repository, so `git pull` never touches them.

## Go back to an earlier version

The database is upgraded with each version, so going back means restoring the backup that `update.sh` made. Anything entered since then is lost.

```
git checkout v1.3.0                         # the version you came from
docker compose up -d --build
./inventoryctl backup list
./inventoryctl restore inventory-….tar      # the one from just before the update
```

Return with `git checkout main` and `./scripts/update.sh`.

## Several servers

Clone the same repository on each. `setup.sh` gives every server its own secrets; never copy `secrets/` between servers that run side by side. To give a second branch the same users and settings, download the configuration backup on the first and restore it on the second.
