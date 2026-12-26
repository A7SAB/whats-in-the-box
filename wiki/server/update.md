# Update and go back

[Wiki](../README.md) › Run the server

New versions bring corrections, some of them for security. Updating takes about five minutes, and the site is away for less than one of them. This page also shows how to return to the old version.

## Before you update

- **Read what changes.** [Changes](../../CHANGELOG.md) lists each version. Some need a small step from you afterwards.
- **Choose a quiet moment.** Anybody who is filling in a form at that moment has to do it again.
- **See which version you have.** It is at the bottom of **Administration**, **Settings**.

## Update

```
cd /opt/whats-in-the-box
git pull
./scripts/update.sh
```

`git pull` downloads the new version. It never touches your configuration, your secrets or your data, because those aren't part of the download.

`update.sh` then does the rest:

```mermaid
flowchart TD
  A["Adds new settings<br/>and folders"] --> B["Makes a <b>full backup</b>"]
  B --> C{"Did that work?"}
  C -- "No" --> X["Stops. The old<br/>version keeps running"]
  C -- "Yes" --> D["Builds the new version"]
  D --> E["Changes the database<br/>to the new form"]
  E --> F["Starts the new version"]
  F --> G["Shows the state<br/>of the containers"]
```

At the end, check:

1. All containers say **healthy**, or **Up** for the proxy.
2. `./inventoryctl health` says OK everywhere.
3. You can sign in, and search for something.

**Write down the name of the backup** that it printed, such as `inventory-20260101-101500.tar`. You need it if you want to go back.

## If the update fails

| What you see | What happened | What to do |
| --- | --- | --- |
| It stops at the backup | The disk is full, or the folder can't be written to. Nothing was changed | `./inventoryctl health` says which. Solve it, and run `update.sh` again |
| “git pull” says that your changes would be overwritten | Somebody edited a file of the application | `git status` shows which. Put your own changes to the containers in `docker-compose.override.yml`, which is yours |
| It takes long at “go build” | The web server is made on your server when it has a new version. This takes a few minutes, more on a slow server | Wait |
| It stops while building | Usually the internet connection. If it says “signal: killed”, the server has too little memory: 2 GB is the minimum. The old version is still running | Run it again |
| `web` isn't there, and `migrate` says “Exited (1)” | The database couldn't be changed. A change that fails is taken back | `docker compose logs migrate`. Then [go back](#go-back-to-the-old-version), and [report it](https://github.com/A7SAB/whats-in-the-box/issues) |

## Go back to the old version

Each version changes the form of the database a little, and an old version can't read the new form. So going back means two things: the old program **and** the old data.

> [!CAUTION]
> Everything that was entered since the update is lost. If the new version works and only something small bothers you, wait for the next one instead.

```
git checkout v1.6.0
docker compose up -d --build
./inventoryctl backup list
./inventoryctl restore inventory-20260101-101500.tar
```

Replace `v1.6.0` with the version that you came from, and the name of the file with the backup from just before the update. [Changes](../../CHANGELOG.md) lists all versions.

To return to the newest version later:

```
git checkout main
./scripts/update.sh
```

## After updating to version 1.7

Everything that you own stays as it was, with its numbers, places and printed labels. One thing looks different:

**Models that nothing was ever added to are now templates.** Perhaps you typed in ten cables that you might buy one day, or took them over from a pack. They filled the catalogue with zeros. The update turns each of them into a [template](../administration/templates.md), so you can still choose them when you add something. The audit log lists each one as “Turned an empty model into a template”, with all details, also its usual place.

| | Before | After |
| --- | --- | --- |
| A model with stock, or that ran out | In the catalogue | In the catalogue |
| A model that nobody ever had | In the catalogue, with 0 | Under **Categories and templates** |

What to look at afterwards:

- **Who may change templates?** Administrators and Inventory Managers can. For other people, give the new permission “Manage templates, and change what they lock”.
- **Running low** on the dashboard is now [Needs attention](../inventory/needs-attention.md). Your numbers to warn at still apply.
- **Scripts that read the CSV export** see six new columns at the end: `tracking`, `attributes`, `version`, `condition`, `batch` and `expires`.
- **Inventory backups** from version 1.2 to 1.6 can still be restored. They take the same step. Older versions refuse a backup from 1.7.

> [!CAUTION]
> Update with `./scripts/update.sh`, not with `docker compose up` by hand. Both change the database, but only the script makes a backup first.

## From version 1.3 or older

Version 1.4 sorted all items into models. The update does this by itself. Nothing is added up or lost, and all printed labels keep working.

- Items with the same category, name, brand, numbers and unit came under one model. The audit log lists each combination as “Upgrade to 1.4”.
- An item with a serial number became a piece. Other items kept their amount. Use [Split into pieces](../inventory/quantities-and-moving.md#split-an-amount-into-pieces) where you want to follow each one.
- *Object types* are gone. Their extra details moved to the categories that used them.
- Groups no longer belong to a category. If two categories had a group with the same name, they are now called, for example, “Switches – Spares”. Rename them as you like.
- Serial numbers such as “n/a” were kept. Search for them, and clear them.

## After updating to version 1.6

- Under **Categories and templates**, check that things which people bring back are followed **piece by piece**. Since this version, taking a counted thing means that it is used up.
- Roles that could read the audit log also got the permission to see who has what, because the names are in the log.
- Labels of *things* from before 1.6.1 ask for a sign-in. Print them again if visitors should be able to read them.
