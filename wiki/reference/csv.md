# CSV columns

[Wiki](../README.md) › Reference

The exact format of the files for import and export. [Import and export](../inventory/import-and-export.md) has the steps, and [An import fails](../problems/import-fails.md) explains the messages.

## The file

| | |
| --- | --- |
| **Encoding** | UTF-8. In Excel: “CSV UTF-8” |
| **Separator** | Comma, semicolon or tab. The application recognises which one you use |
| **First row** | The names of the columns, in English, in any order |
| **Largest size** | 5 MB, and 20,000 rows |

Only `name`, `category`, `quantity` and `room` must exist. You can leave out all other columns. An unknown column is refused, so that a typing mistake doesn't go unnoticed.

## The columns

| Column | Belongs to | What goes in | Example |
| --- | --- | --- | --- |
| `name` | Model | The name. **Always needed** | `FortiGate 60F` |
| `category` | Model | One category. **Always needed** | `Firewalls` |
| `manufacturer` | Model | The brand | `Fortinet` |
| `model_number` | Model | | `FG-60F` |
| `part_number` | Model | | |
| `unit` | Model | What you count. Empty means `pcs` for a new model | `box` |
| `description` | Model | | |
| `low_stock_at` | Model | Warn at this total or below | `10` |
| `piece` | Piece | The number of the piece | `1` |
| `serial_number` | Piece | | `FGT60F-EXAMPLE-01` |
| `piece_description` | Piece | About this one piece | |
| `extra` | Piece | Extra details of the category, with a bar between them | `MAC address: aa:bb:cc \| Support until: 2027-01-31` |
| `groups` | Item | One or more, with a bar between them | `Spares \| Branch opening kit` |
| `notes` | Item | | |
| `owner` | Item | A username or a name, for personal things. Empty for things of the organisation | `sara` |
| `quantity` | Stock record | A whole number. **Always needed** | `20` |
| `room` | Location | **Always needed**, except when the quantity is 0 | `Equipment room` |
| `cabinet` | Location | The cabinet, rack or shelf in the room | `Cabinet A` |
| `spot` | Location | The box, drawer or shelf | `Box A-02` |

## How a row is understood

```mermaid
flowchart TD
  R["A row"] --> M{"Is there a model with the same<br/>category, name and numbers?"}
  M -- "No" --> M1["Make a new model"]
  M -- "Yes" --> P
  M1 --> P{"Does it have a piece number<br/>or a serial number?"}
  P -- "Yes" --> P1["It is <b>one piece</b>"]
  P -- "No" --> C1["It is <b>an amount</b><br/>in this place"]
  P1 --> E{"Does this piece exist?"}
  E -- "Yes" --> E1["Update it. This is<br/>where it is now"]
  E -- "No" --> E2["Add it"]
  C1 --> F["Set the number in this place<br/>to the quantity in the row"]
```

- Upper and lower case make no difference when names are compared.
- **A piece** can be 1 or 0. With 1, it is in the place in the row, and leaves its old one. If somebody has it at the moment, a row with 1 is refused, because it can't be in two places. An export writes 0 for such a piece, so you can import it again without problems.
- **An amount** replaces the number in that place. Other places stay as they are.
- **An empty cell changes nothing.** You can't clear a brand with an import. Do that in the browser.
- **`owner`** is used only for new rows. It never changes the owner of something that exists.
- **`low_stock_at`** and other details of the model can be in several rows. If the numbers differ, the highest is used.

## Protection against formulas

In an export, a cell that starts with `=`, `+`, `-` or `@` gets an apostrophe in front of it. A spreadsheet program could otherwise run it as a formula. The import removes the apostrophe again.

## Files from older versions

Exports of version 1.3 have the columns `group` and `type`. They still work.

## A complete example

```
name,category,groups,quantity,unit,room,cabinet,spot,manufacturer,model_number,serial_number,low_stock_at
FortiGate 60F,Firewalls,Spares,1,,Equipment room,Cabinet A,Box A-02,Fortinet,FG-60F,FGT60F-EXAMPLE-01,
FortiGate 60F,Firewalls,Spares,1,,Equipment room,Cabinet B,Box B-01,Fortinet,FG-60F,FGT60F-EXAMPLE-02,
"Ethernet cable Cat6, 2 m",Cables,,20,pcs,Equipment room,Cabinet A,Box A-02,,,,10
"Ethernet cable Cat6, 2 m",Cables,,12,pcs,Equipment room,Cabinet B,Box B-03,,,,10
```

A text with a comma in it needs quotation marks. Excel adds them by itself.
