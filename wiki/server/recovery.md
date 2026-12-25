# Recover from a disaster

[Wiki](../README.md) › Run the server

The disk is broken, the server is gone, or the data is damaged. This page shows how to bring everything back. Read it once **before** you need it.

As long as you can sign in as an administrator, the browser is enough, also for a full backup: see [Restore from a file](../administration/backups.md#restore-from-a-file).

## Which way do you need?

```mermaid
flowchart TD
  A["Something is wrong"] --> B{"Does the server<br/>itself still work?"}
  B -- "Yes" --> C{"What is wrong?"}
  C -- "A few things were<br/>deleted or changed" --> D["Look in the audit log, and<br/>correct them by hand"]
  C -- "Much of the inventory<br/>is wrong" --> E["Restore a part,<br/>in the browser"]
  C -- "Everything, or<br/>you can't sign in" --> F["Restore everything"]
  B -- "No" --> G["Build a new server"]
```

Always start with the smallest step that helps. A restore takes back **everything** since the backup, also the good work of your colleagues.

## Restore everything

This replaces the whole database and all files with a full backup. You need a terminal on the server. Without one, [upload the backup in the browser](../administration/backups.md#restore-everything). Use the terminal when nobody can sign in, or when the file is larger than 1 GB.

> [!CAUTION]
> Everything that was entered after the backup is lost, and everybody has to sign in again. The state from just before is saved first, so you can return to it.

1. Tell people that the inventory is away for a few minutes.
2. See which backups there are:

    ```
    ./inventoryctl backup list
    ```

3. Check the one that you want. This changes nothing:

    ```
    ./inventoryctl backup verify inventory-20260101-020000.tar
    ```

    You should see: “The backup is complete and undamaged”, with the number of files, and the version that made it.

4. Restore it:

    ```
    ./inventoryctl restore inventory-20260101-020000.tar
    ```

5. It asks you to type the word `restore`. Anything else stops here, and says “Cancelled. Nothing was changed.”
6. At the end you see:

    ```
    Restored inventory-20260101-020000.tar. Everyone has been signed out.
    The previous state is in inventory-20260102-093015.tar.
    ```

7. Open the site, sign in, and look for something that you know.

### What happens in the meantime

```mermaid
sequenceDiagram
  actor Lina
  participant CLI as inventoryctl
  participant Web as web and scheduler
  participant BK as Backups folder
  participant DB as Database and files
  Lina->>CLI: restore, and types the word
  CLI->>Web: Stop
  CLI->>BK: Check every part of the backup
  CLI->>BK: Save the present state as a new backup
  CLI->>DB: Replace the data
  Note over CLI,DB: If this fails, the database<br/>stays as it was
  CLI->>DB: Bring it to this version
  CLI->>Web: Start
  CLI-->>Lina: Restored
```

A backup from an older version is brought to the present version. One from a newer version is refused, until you [update](update.md).

### Was that the wrong backup?

Restore the one that it made just before. Its name is in the last line.

## Build a new server

**You need:**

| What | Where it comes from | Without it |
| --- | --- | --- |
| A full backup, `inventory-….tar` | Every night, in the backups folder | Nothing can be restored |
| The server files, `server-files-….tar.enc` | `./scripts/backup-server-files.sh` | It works, but see [below](#without-the-server-files) |
| Its passphrase | Your password manager or safe | The same as without the file |

1. Do steps 1 and 2 of [Install the server](install.md): Docker, and the application. **Don't run `setup.sh`.**
2. Copy both files to the new server, into the folder of the application.
3. Put back the server files. It asks for the passphrase:

    ```
    ./scripts/restore-server-files.sh server-files-20260101-120000.tar.enc
    ```

    You should see “Kept the certificate authority: devices don't need a new certificate.”

4. Look at `.env`. Is `BACKUP_PATH` right on the new machine? Copy the full backup into that folder, and allow the application to read it. With the default folder:

    ```
    sudo cp inventory-20260101-020000.tar backups/
    sudo chown -R 10001:10001 backups
    ```

5. Start everything, and wait until `docker compose ps` says healthy:

    ```
    docker compose up -d --build
    ```

6. Restore the backup:

    ```
    ./inventoryctl restore inventory-20260101-020000.tar
    ```

7. Let the name lead to the new server, in your DNS.
8. Sign in, look at some items and photos, and scan a label.

Labels, accounts, passwords and two-step sign-in all work as before. Phones don't show a warning.

### Without the server files

Run `./scripts/setup.sh` instead of step 3. The inventory comes back completely, but the keys are new:

- Each device needs the [new certificate](address-and-certificate.md#install-the-certificate-on-devices).
- Everybody with two-step sign-in has to set it up again. An administrator does this for them with **Turn off two-step sign-in**. If no administrator can sign in, use `./inventoryctl user reset-2fa NAME`.

## If the restore fails

| Message | What it means | What to do |
| --- | --- | --- |
| “There is no backup called …” | The name is wrong, or the file isn't in the folder from `BACKUP_PATH` | `./inventoryctl backup list` shows what it sees |
| “The backup is damaged: database.dump doesn't match its checksum.” | The file changed after it was made, for example because a copy was cut off | Use another copy, or an older backup |
| “The backup is incomplete.” | A part is missing | The same |
| “This backup comes from a newer version of the application. Update first, then restore.” | The program is older than the backup | [Update](update.md), then restore |
| “Another backup or restore is running.” | Two at the same time would disturb each other | Wait a few minutes |

In all of these cases your present data stays as it is, and the site starts again.

## Practise

Twice a year, build the server on a spare machine, with the steps above. A virtual machine on your own computer is enough. You find out:

- whether you still have the passphrase
- whether the backup is complete
- how long it takes, so that you can answer when somebody asks in an emergency

Don't let the name in the DNS lead to the practice machine. On your own computer, add the name with the address of the practice machine to the file `hosts`, and remove it afterwards. Delete the machine when you are done, because it holds a complete copy of your data.
