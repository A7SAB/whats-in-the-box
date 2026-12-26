# Install the server

[Wiki](../README.md) › Run the server

This guide takes you from an empty machine to the first sign-in. Plan about an hour, most of it waiting. You need to be able to open a terminal on a Linux server and type commands. You don't need to know Docker: each command is explained.

## What you will build

The inventory runs on one machine in your own network, in a few containers. A container is a small, closed box that holds a program with everything it needs. Docker starts them and keeps them running.

```mermaid
flowchart LR
  subgraph net ["Your network"]
    PH["Phones"]
    PC["Computers"]
    subgraph srv ["Your server"]
      PX["proxy<br/>HTTPS"] --> WEB["web<br/>the pages"]
      WEB --> DB[("db<br/>the data")]
      SCH["scheduler<br/>backups"] --> DB
      SCH --> BK[("backups folder,<br/>on another disk")]
    end
    PH --> PX
    PC --> PX
  end
```

Nothing in it needs the internet, once it is built. [Application architecture](../reference/architecture.md) explains each part.

## Before you start

| You need | Details |
| --- | --- |
| **A Linux server** | Debian or Ubuntu are the easiest. A virtual machine is fine. The commands were written for these two |
| **Processor and memory** | 2 cores, and 4 GB of memory. 2 GB is the minimum |
| **Disk** | 32 GB. More, if you will add thousands of photos |
| **A second disk or a network share** | For backups. You can add it later, but don't forget it |
| **A fixed address** | Give the server a fixed IP address, or a reservation in your DHCP server |
| **A name** | Such as `inventory.example.com` or `inventory.lan`. See [Address and certificate](address-and-certificate.md#choose-a-name) |
| **Internet access** | For the installation and for updates |

**On Proxmox,** use a virtual machine, with the processor type `host`. The makers of Proxmox advise against Docker on the host itself or in an LXC container. Turn on **Start at boot**.

**Check the clock.** Run `timedatectl`. It should say “System clock synchronized: yes”. If the clock is wrong, the codes for two-step sign-in are refused.

## Step 1: Install Docker

Follow the instructions of Docker for [Debian](https://docs.docker.com/engine/install/debian/) or [Ubuntu](https://docs.docker.com/engine/install/ubuntu/). Don't use the package `docker.io` from the distribution, because its Compose is often too old.

Then check the version, and install Git:

```
docker compose version
sudo apt install git
```

You need Docker Compose **2.24 or newer**.

Run the next steps as `root`, or as a user in the group `docker`.

> [!WARNING]
> Whoever is in the group `docker` can do everything on this server, like `root`. Add only people who look after it.

## Step 2: Get the application

```
sudo mkdir -p /opt/whats-in-the-box
sudo chown "$USER" /opt/whats-in-the-box
git clone https://github.com/A7SAB/whats-in-the-box.git /opt/whats-in-the-box
cd /opt/whats-in-the-box
```

This makes a folder, and downloads the application into it. **Run all other commands in this manual in this folder.**

## Step 3: Prepare it

```
./scripts/setup.sh
```

It asks for the name or IP address that people will type. Type the name without `https://`, such as `inventory.example.com`. You can change it later in the browser.

You should see:

```
Created .env
Created secrets/db_admin_password
Created secrets/db_password
Created secrets/django_secret_key
Created secrets/field_encryption_key
Ready. Next: docker compose up -d --build
```

The script made the configuration file `.env`, and four random secrets that nobody has to remember. You can run it again at any time. It never overwrites anything.

**If it says “Run this so that backups can be written”,** copy the command behind it and run it. The application works as user number 10001, and that user must be allowed to write in the folder for backups.

## Step 4: Check the configuration

Open the file in an editor:

```
nano .env
```

Three lines deserve a look now. The others are fine as they are, and all are explained in [Configuration file](../reference/configuration.md).

| Line | What to set |
| --- | --- |
| `TIME_ZONE=UTC` | Your own, such as `Europe/Berlin` or `Asia/Amman`. Otherwise all times are off by some hours |
| `BACKUP_PATH=./backups` | A folder on another disk or a network share, such as `/mnt/backups` |
| `ALLOWED_NETWORKS=private_ranges` | Leave it, if everybody is in a normal internal network. Add the range of your VPN if it isn't a private one |

If you changed `BACKUP_PATH`, make the folder ready:

```
sudo mkdir -p /mnt/backups
sudo chown 10001:10001 /mnt/backups
```

## Step 5: Start it

```
docker compose up -d --build
```

The first time, this takes 5 to 10 minutes, or longer on a slow server. Docker downloads what it needs, and builds the application and its web server here. This takes about 3 GB of disk while it builds. Then check:

```
docker compose ps
```

`db`, `web` and `scheduler` should say **healthy**. `proxy` has no such check, and only says **Up**. If one of them says “starting”, wait a minute and look again. `migrate` isn't in the list: it prepared the database, and has finished.

## Step 6: Make your account

**There is no default username or password.** You make the first administrator yourself:

```
./inventoryctl create-admin lina --name "Lina Farouk"
```

It asks for a password twice. You don't see anything while you type. At least 12 characters are needed.

## Step 7: Open it

1. Make sure that the name leads to your server. On your computer, run `ping inventory.example.com`, and check that the answer comes from the address of the server. If not, follow [Address and certificate](address-and-certificate.md#let-the-name-lead-to-the-server).
2. Open `https://inventory.example.com` in a browser.
3. The browser warns that the connection isn't private. This is expected: the server made its own certificate, and your computer doesn't know it yet. [Install the certificate](address-and-certificate.md#install-the-certificate-on-devices) to get rid of the warning for good.
4. Sign in with the account from step 6.

You see an empty dashboard. The inventory is running.

## What next

In this order:

1. [Install the certificate](address-and-certificate.md#install-the-certificate-on-devices) on your own computer and phone.
2. [Save the server's own files](maintenance.md#save-the-servers-own-files) with one command.
3. Go through the list in [Secure the server](security.md) before other people use it.
4. Set up the inventory with the tutorial [Set up an equipment room](../start/set-up-an-equipment-room.md).

## If something goes wrong

| What you see | Cause | What to do |
| --- | --- | --- |
| “permission denied while trying to connect to the Docker daemon socket” | Your user isn't in the group `docker` | Use `sudo`, or add the user to the group and sign in again |
| “Run scripts/setup.sh first” | There is no `.env` | Do step 3 |
| “port is already allocated”, or “address already in use” | Another program uses port 80 or 443, such as a web server | Stop it, or set other ports in `.env` with `HTTPS_PORT` and `HTTP_PORT`. People then type `https://inventory.example.com:8443` |
| The build stops with an error about a download | The server can't reach the internet | Check the DNS and the proxy of the server |
| `web` is “unhealthy” or restarts again and again | The log says why | `docker compose logs web --tail 50` |
| “Can't reach the database. Is the db service running?” | The database is still starting, or it stopped | Wait a minute, then `docker compose ps` and `docker compose logs db` |
| The browser can't find the page | The name, the network, or the firewall | [The site doesn't open](../problems/site-does-not-open.md) |

> [!CAUTION]
> Did you lose the folder `secrets/` after the first start, or make a new one? The database then refuses the new password, and the site doesn't start. Put the old folder back. Don't delete the database to “start fresh”, unless there is nothing in it yet.

## More than one server

Clone the application on each server, and run `setup.sh` on each. Every server then has secrets of its own. Never copy the folder `secrets/` to a second server that runs beside the first.

To give a second branch the same accounts and settings, download the *server configuration* [backup](../administration/backups.md) on the first, and restore it on the second. For the same categories and locations, [share a pack](../administration/packs.md#share-your-own-lists).
