# Command line

[Wiki](../README.md) › Reference

`./inventoryctl` does on the server what you otherwise do in the browser. Use it when nobody can sign in, for backups and restores, and in scripts.

- Run it in the folder of the application.
- Add `--help` to any command for all its options, such as `./inventoryctl item add --help`.
- It follows the same rules as the browser. A serial number that exists already is refused here too.
- Everything that it changes is in the audit log, as “Command line”.
- Whoever may run Docker on the server may do everything here. There is no sign-in.

**Passwords are never part of a command,** because other users of the server could see them there. You are asked for them. In a script, use `--password-stdin` or `--passphrase-stdin`:

```
printf '%s' "$NEW_PASSWORD" | ./inventoryctl user create nina --role standard-user --password-stdin
```

## Users

| Command | What it does |
| --- | --- |
| `create-admin NAME` | Makes an administrator. The first account of a new installation. Also `--name` and `--email` |
| `user list` | Shows all users, with their role, whether they are active, and whether two-step sign-in is on |
| `user create NAME` | Makes a user. `--role` is one of the names below, and `standard-user` is the usual one |
| `user edit NAME` | Changes the full name (`--name`), the email address (`--email`) or the username (`--rename`) |
| `user set-role NAME ROLE` | Gives another role |
| `user grant NAME PERMISSION` | Gives one extra permission, such as `holders.view` |
| `user revoke NAME PERMISSION` | Takes it back |
| `user reset-password NAME` | Sets a temporary password |
| `user reset-2fa NAME` | Turns off two-step sign-in, for example after a phone was lost |
| `user deactivate NAME` | Blocks an account, and ends its sessions |
| `user activate NAME` | Lets it sign in again |
| `role list` | Shows the roles, and what they may do |

The names of the roles are `administrator`, `inventory-manager`, `standard-user` and `view-only`. The names of the permissions are in [Permissions](permissions.md#what-each-one-allows).

```
$ ./inventoryctl user list
USERNAME  ROLE               ACTIVE  TWO-STEP  NAME
lina      administrator      yes     off       Lina Farouk
omar      inventory-manager  yes     off       Omar Nasser
sara      standard-user      yes     off       Sara Haddad
tom       view-only          yes     off       Tom Becker
```

## Locations

| Command | What it does |
| --- | --- |
| `location list` | Shows all places with their numbers |
| `location add --room ROOM` | Adds one. `--cabinet` is what it is in, `--spot` is its own name, and `--kind` is `place`, `cabinet`, `shelf`, `box` or `drawer` |
| `location add-boxes --room ROOM --count 6` | Adds several numbered ones. `--kind` is `box`, `drawer` or `shelf` |

This makes the equipment room of the examples:

```
./inventoryctl location add --room "Equipment room"
./inventoryctl location add --room "Equipment room" --spot "Cabinet A" --kind cabinet
./inventoryctl location add --room "Equipment room" --cabinet "Cabinet A" --spot "Box A-01" --kind box
```

## Items

An item is known by its ID. It is in the list, and in the address of its page: `/items/12/`.

| Command | What it does |
| --- | --- |
| `item list [WORDS]` | Searches, as in the browser. `--limit` sets how many you see |
| `item show ID` | Shows everything about one, also its version, condition and attributes |
| `item add --name … --category … --room …` | Adds to a model, or makes a new one. With `--cabinet`, `--spot`, `--quantity`, `--serial-number`, `--group` and more. For models with versions, labels or batches: `--variant "Color: Green"`, `--condition Used`, `--batch`, `--expires 2027-03-31` |
| `item condition ID LABEL` | Gives another condition label. `--quantity 2` for only two of them. If they are in several places, say which with `--room`, `--cabinet` and `--spot` |
| `item edit ID` | Changes details. `--group ""` takes it out of all groups |
| `item stock ID --change N` | Adds or takes. `--change -2` takes two. If it is in several places, say which with `--room`, `--cabinet` and `--spot`. `--note` goes in the history |
| `item archive ID`, `item restore ID` | Hides it, and brings it back |
| `item delete ID` | Deletes it for good. It asks first, unless you add `--yes` |

```
$ ./inventoryctl item list forti
ID  ITEM              CATEGORY   SERIAL             QTY    WHERE
1   FortiGate 60F #1  Firewalls  FGT60F-EXAMPLE-01  1 pcs  Equipment room, Cabinet A, Box A-02 (1)
2   FortiGate 60F #2  Firewalls  FGT60F-EXAMPLE-02  1 pcs  Equipment room, Cabinet B, Box B-01 (1)
2 items
```

```
./inventoryctl item add --name "FortiGate 60F" --category Firewalls --manufacturer Fortinet \
  --model-number FG-60F --serial-number FGT60F-EXAMPLE-03 \
  --room "Equipment room" --cabinet "Cabinet A" --spot "Box A-02"
```

Two black spools of filament, and one of the five that you have was opened:

```
./inventoryctl item add --name "PLA filament" --category "3D printing" \
  --manufacturer "Example Plastics" --unit spools --variant Black \
  --quantity 2 --room "Equipment room" --spot "Tall shelf"
./inventoryctl item condition 14 Used --quantity 1
```

Give the brand and the unit as well, exactly as the model has them. Otherwise the command looks for another model with this name, and says “version: “PLA filament” has no versions.”

## Import and export

The command works inside a container, which can't see the files on your server. So send files through it with `-`, `<` and `>`:

```
./inventoryctl import-csv - --check < stock.csv
./inventoryctl import-csv - --create-missing < stock.csv
./inventoryctl export-csv > stock.csv
```

`--check` only looks for problems. `--create-missing` makes categories, groups, places, versions, attributes and condition labels that don't exist. [CSV columns](csv.md) describes the file.

## Backups and restores

| Command | What it does |
| --- | --- |
| `backup create` | Makes a full backup now |
| `backup list` | Shows the full backups |
| `backup verify NAME` | Checks one for damage. Changes nothing |
| `backup inventory` | Saves only the inventory (`.zip`) in the backups folder |
| `backup config` | Saves only accounts, roles and settings (`.config`), with a passphrase |
| `restore NAME` | **Replaces everything** with a full backup |
| `restore-inventory NAME` | **Replaces the inventory** |
| `restore-config NAME` | **Replaces accounts, roles and settings** |

> [!CAUTION]
> The three restore commands replace what you have, and stop the site while they work. They ask you to type `restore`, unless you add `--yes`. The present state is saved first. Read [Recover from a disaster](../server/recovery.md) before you use them.

The name is only the name of the file, without its folder. The file must be in the folder from `BACKUP_PATH`.

## Everything else

| Command | What it does |
| --- | --- |
| `health` | Checks the database, the folders and the age of the last backup. It ends with 1 if something failed. See [Is everything well?](../server/maintenance.md#is-everything-well) |
| `site-name "Main office"` | Changes the name at the top left. Without a name, it shows the present one |
| `migrate` | Brings the database to the form of this version. The normal start does this by itself |

## In scripts

Each command ends with 0 if it worked, and with another number if it didn't. It works without a terminal, so you can use it from `cron`. This makes an extra backup before each weekend:

```
0 17 * * 5 cd /opt/whats-in-the-box && ./inventoryctl backup create
```

## Messages

| Message | Cause | What to do |
| --- | --- | --- |
| “Can't reach the database. Is the db service running?” | The database is stopped, or still starting | `docker compose ps` |
| “service "scheduler" is not running” | The application is stopped | `docker compose up -d` |
| “There is no role called boss. Choose from: …” | A typing mistake | Use one of the names that it lists |
| “PLA filament has no condition label Dusty. It has: Unused, Used, Almost empty, Do not have” | A spelling mistake, or the model doesn't have this label | Use one of those, or add it in the [settings of the model](../inventory/model-settings.md#condition-labels) |
| “Say which location with --room, --cabinet and --spot.” | The item is in more than one place | Add them |
| “Use a passphrase of at least 12 characters.” | Too short | Use a few words |
