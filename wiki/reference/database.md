# Database

[Wiki](../README.md) › Reference

The tables of the inventory, how they are related, and the rules that the database itself enforces. This page is for developers, and for administrators who want to read the data with their own tools. [How the inventory is organised](../concepts/how-it-fits-together.md) explains the same ideas without tables.

> [!CAUTION]
> Reading the database is fine. **Don't change it by hand.** The application keeps rules that the database doesn't know, and writes each change in the audit log. Use the browser, an [import](../inventory/import-and-export.md), or the [command line](command-line.md).

## The inventory

```mermaid
erDiagram
  CATEGORY ||--o{ PRODUCT : "contains"
  CATEGORY ||--o{ CATEGORYFIELD : "asks for"
  TEMPLATE |o--o{ PRODUCT : "was copied into"
  ATTRIBUTE ||--o{ PRODUCTATTRIBUTE : "is used as"
  PRODUCT ||--o{ PRODUCTATTRIBUTE : "has"
  PRODUCT ||--o{ VARIANT : "comes in"
  VARIANT |o--o{ ITEM : "is kept as"
  PRODUCT ||--o{ ITEM : "exists as"
  ITEM ||--o{ STOCK : "is kept as"
  LOCATION ||--o{ STOCK : "holds"
  ITEM ||--o{ LOAN : "is taken as"
  LOCATION ||--o{ LOAN : "belongs in"
  ITEM }o--o{ GROUP : "is in"
  ITEM ||--o{ ATTACHMENT : "has"
  CATEGORY {
    string name
    string tracking "pieces or counted"
  }
  PRODUCT {
    string name "FortiGate 60F"
    int low_stock_at
    int next_number "for the next piece"
    json conditions "its condition labels"
  }
  VARIANT {
    string name "Black"
    int low_stock_at "empty: as the model"
  }
  ATTRIBUTE {
    string label "Color"
    string kind
  }
  ITEM {
    int number "1, or empty when counted"
    string condition "a label of its model"
    string batch
    date expires
    string serial_number
    string owner_name "for personal things"
  }
  STOCK {
    int quantity
  }
  LOCATION {
    int id "the number on the label"
    string room
    string cabinet
    string spot
  }
  LOAN {
    int quantity
    string person
    bool for_good "given out"
    datetime returned_at "empty while it is out"
  }
```

The names in the database differ a little from those on the screen:

| On the screen | Table | Why |
| --- | --- | --- |
| Model | `inventory_product` | In Django, “model” already means something else |
| Piece, or counted item | `inventory_item` | One table for both. A piece has a `number`, and a counted item doesn't |
| In use, Given out | `inventory_loan` | `for_good` tells the two apart |
| Version | `inventory_variant` | `version` is already the number that goes up with each change |
| Record | `inventory_item` | One row for each version, condition and batch |
| Setting “How do you want to keep track?” | `inventory_product.tracking` | Empty means: as the category |
| Brand | `manufacturer` | |

### The example in the tables

FortiGate 60F #1 is in Box A-02, and 35 cables are in three boxes:

| `inventory_product` | id | name | next_number |
| --- | ---: | --- | ---: |
| | 1 | FortiGate 60F | 3 |
| | 4 | Ethernet cable Cat6, 2 m | 1 |

| `inventory_item` | id | product_id | number | serial_number |
| --- | ---: | ---: | ---: | --- |
| | 1 | 1 | 1 | FGT60F-EXAMPLE-01 |
| | 2 | 1 | 2 | FGT60F-EXAMPLE-02 |
| | 8 | 4 | *empty* | |

| `inventory_stock` | item_id | location_id | quantity |
| --- | ---: | ---: | ---: |
| | 1 | 4 (Box A-02) | 1 |
| | 2 | 7 (Box B-01) | 1 |
| | 8 | 3 (Box A-01) | 3 |
| | 8 | 4 (Box A-02) | 20 |
| | 8 | 9 (Box B-03) | 12 |

For filament in four colors, `inventory_product` has one row, `inventory_variant` four, and `inventory_item` one for each version and condition that exists. The attribute “Color” is one row in `inventory_attribute`, and `inventory_productattribute` says that it makes versions here.

There is no column for a total. The application adds up the stock records each time.

### All tables of the inventory

| Table | Important columns | Rules that the database enforces |
| --- | --- | --- |
| `inventory_category` | name, icon, colour, tracking, what is asked for, is_archived | The name is unique, without looking at capitals |
| `inventory_categoryfield` | category, label, kind, required, warn_days | The label is unique within its category |
| `inventory_product` | category, name, manufacturer, model_number, part_number, unit, description, image, usual_location, low_stock_at, next_number, version. The settings: tracking, comes_back, alert_on, alert_scope, alert_place, conditions, batches, expiry_days, check_days, locks, template | Category, name, brand, numbers and unit together are unique. A category that is used can't be deleted |
| `inventory_attribute` | label, kind | The label is unique, without looking at capitals |
| `inventory_productattribute` | product, attribute, level, value, choices, required, warn_days, is_off | Each attribute once for a model, with choices of its own. `level` is item, version or piece |
| `inventory_variant` | product, name, values, low_stock_at, alert_on, is_archived | The name is unique within its model |
| `inventory_template` | name, category, details, setup, image, is_archived | The name is unique within its category. A category that is used can't be deleted |
| `inventory_item` | product, number, variant, condition, batch, expires, checked_at, serial_number, description, notes, extra, owner, owner_name, code, is_archived, version | The number is unique within its model |
| `inventory_stock` | item, location, quantity | One row for each pair. The quantity is never below 0 |
| `inventory_location` | kind, room, cabinet, spot, code, checked_at, checked_by, is_archived | Room, cabinet and spot together are unique. The `id` is never used again |
| `inventory_group` | name, description, is_archived | The name is unique |
| `inventory_loan` | item, quantity, person, holder, for_good, source (empty if it came straight from its owner), due, note, lent_at, returned_at, ended | At least 1 |
| `inventory_attachment` | item, file, name, content_type, size | Deleted together with its item |
| `inventory_pack`, `inventory_logo` | The content of a pack, and its pictures | Each pack once |
| `inventory_savedfilter` | user, name, query | |

A room is a row with only `room`. A cabinet is a row with `room` and `spot`. A box in it is a row with all three.

## Accounts

```mermaid
erDiagram
  ROLE ||--o{ USER : "has"
  ROLE }o--o{ CAPABILITY : "gives"
  USER }o--o{ CAPABILITY : "extra"
  USER ||--o{ DEVICE : "stays signed in on"
  USER ||--o{ RECOVERYCODE : "has"
  USER ||--o{ AUDITEVENT : "causes"
  USER |o--o{ LOAN : "has"
  USER |o--o{ ITEM : "owns"
```

| Table | Important columns | Good to know |
| --- | --- | --- |
| `accounts_user` | username, email, full_name, role, password, totp_secret, is_active, must_change_password | The password is a hash that can't be turned back. The key for two-step sign-in is encrypted. Users are never deleted |
| `accounts_role`, `accounts_capability` | name, short name | “Capability” is the name of a permission in the code |
| `accounts_device` | user, label, digest, expires_at | Only a fingerprint of the cookie, not the cookie itself |
| `accounts_recoverycode` | user, digest, used_at | The same |
| `accounts_loginthrottle` | key, attempts, locked_until | Counts wrong attempts |

## The system

| Table | What is in it |
| --- | --- |
| `audit_auditevent` | The audit log: time, actor, address, action, what it was about, and the values before and after. A trigger in the database refuses each change and deletion |
| `core_sitesettings` | One row with all settings. A second row isn't possible |
| `core_backupjob`, `core_restorejob` | The backups and restores that are waiting, running or finished |
| `documents_document` | Finished PDFs. They are deleted after a day |
| `documents_outgoingemail` | The queue for email |

## Rules that the application enforces

The database alone can't know these. They are in the services, with a lock on the row while it changes:

- A piece is in one place, or with one person, but never both.
- A serial number is used only once, without looking at capitals.
- If two people change the same item, the second one is told. Each change raises `version`, and a form that was opened with an older version is refused.
- What somebody still has can't be archived or deleted.
- `condition` is the short name of a label in `inventory_product.conditions`. The database doesn't check that it exists.
- Something with only a label has a stock record with 1 or 0. Don't add those up: the 1 only means that it is there.

## Read the data with your own tools

The database isn't reachable from the network, on purpose. On the server, you can open a session that only reads:

```
docker compose exec -e PGOPTIONS="-c default_transaction_read_only=on" db psql -U postgres inventory
```

This example shows how many of each counted model there are:

```sql
SELECT p.name, sum(s.quantity) AS total
FROM inventory_product p
JOIN inventory_item i ON i.product_id = p.id AND NOT i.is_archived AND i.owner_name = ''
JOIN inventory_stock s ON s.item_id = i.id
GROUP BY p.id, p.name
ORDER BY p.name;
```

Type `\q` to leave. The tables can change with a new version. For a regular evaluation, use the [export](../inventory/import-and-export.md#export) instead: its columns stay the same.

The form of the database changes with the files in `migrations/`. They run by themselves at each start.
