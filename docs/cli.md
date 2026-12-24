# Command line

Run `./inventoryctl` in the installation folder. Add `--help` to any command for its options. It uses the same rules as the browser, and everything it does is in the audit log as “Command line”.

Passwords are typed at a prompt, or piped in with `--password-stdin`. They are never accepted as an argument, because arguments show up in process lists and shell history.

## Users

```
./inventoryctl create-admin sara --name "Sara Lind"
./inventoryctl user create omar --role inventory-manager --email omar@example.com
./inventoryctl user create guest --role view-only
./inventoryctl user list
./inventoryctl user edit omar --name "Omar H." --rename omar.h
./inventoryctl user set-role omar.h standard-user
./inventoryctl user grant omar.h audit.view
./inventoryctl user revoke omar.h audit.view
./inventoryctl user reset-password omar.h
./inventoryctl user reset-2fa omar.h
./inventoryctl user deactivate omar.h
./inventoryctl user activate omar.h
./inventoryctl role list
```

## Items and locations

```
./inventoryctl location add --room "IT Storage Room" --spot "Shelf A2"
./inventoryctl location add-boxes --room "IT Storage Room" --count 10
./inventoryctl location add --room "Server Room" --spot "Cabinet 2" --kind cabinet
./inventoryctl location add-boxes --room "Server Room" --cabinet "Cabinet 2" --kind drawer --count 6
./inventoryctl location list
./inventoryctl item add --name "Catalyst 9200" --category Switches --room "IT Storage Room" --spot "Shelf A2" --quantity 2
./inventoryctl item add --name "FortiGate 60F" --category Firewalls --group Spares --manufacturer Fortinet --model-number FG-60F --serial-number FGT60F123 --room "Network Cabinet" --quantity 1
./inventoryctl item add --name "FortiGate 60F" --category Firewalls --manufacturer Fortinet --model-number FG-60F --room "Network Cabinet" --quantity 5
./inventoryctl item list cisco
./inventoryctl item show 12
./inventoryctl item edit 12 --manufacturer Cisco
./inventoryctl item stock 12 --change -1 --note "Installed on floor 2"
./inventoryctl item archive 12
./inventoryctl item restore 12
./inventoryctl item delete 12
```

`item add` finds the model by its name, brand and numbers, and makes it if it is new. In a category that is followed piece by piece, `--quantity 5` adds five pieces. Use `--group` more than once to put something in several groups.

## CSV

The command runs inside a container, so pass files through `-`:

```
./inventoryctl import-csv - --check < stock.csv
./inventoryctl import-csv - --create-missing < stock.csv
./inventoryctl export-csv > stock.csv
```

An import is all or nothing. Rows with the same category, name, brand, model and part number belong to one model. A row with a `piece` number or a `serial_number` is one piece; any other row is an amount in one place. If it already exists, its quantity at that location is replaced. A `cabinet` column holds the cabinet, rack or shelf that the `spot` is in. An `owner` column holds a username or a name for personal things, and is empty for the company's. It is used for new rows and never changes the owner of something that exists. Files exported by version 1.3, with `group` and `type`, still work.

## Maintenance

```
./inventoryctl health
./inventoryctl migrate
./inventoryctl backup create
./inventoryctl backup list
./inventoryctl backup verify inventory-20260101-020000.tar
./inventoryctl restore inventory-20260101-020000.tar
./inventoryctl backup inventory
./inventoryctl backup config
./inventoryctl restore-inventory inventory-only-20260101-120000.zip
./inventoryctl restore-config server-20260101-120000.config
./inventoryctl site-name "Main Office"
```

`health` ends with an error code when something is broken, so a monitoring tool can use it. Commands work from cron. Add `--yes` to skip the questions that `item delete` and `restore` ask.
