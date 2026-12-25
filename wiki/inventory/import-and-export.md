# Import and export

[Wiki](../README.md) › Running the inventory

Bring in an Excel sheet, or take your list to Excel.

## Import

**Who can do this:** accounts with the permission “Import from CSV”, such as Standard Users.

1. Open the catalogue and select **Import**.
2. **Download the template**, and put your data in its columns.
3. In Excel, choose Save As and pick **CSV UTF-8**.
4. Choose the file and select **Check the file**. Nothing changes yet. You see every problem with its row number, or how many items would be added and changed.
5. When there are no problems, choose the file again and select **Import**.

**It is all or nothing.** If one row has a problem, nothing is imported.

Tick **Create missing categories, groups and locations** if they aren't there yet. Check the spelling first: “Shelf A2” and “Shelf A-2” become two shelves.

## The columns

Only `name`, `category`, `quantity` and `room` must be filled in.

| Column | What goes in |
| --- | --- |
| `name` | The name of the model |
| `category` | One category |
| `groups` | One or more, with a bar between them: `Head office \| Spares` |
| `description` | About the model |
| `quantity` | A whole number |
| `unit` | Such as pcs, boxes or metres |
| `room`, `cabinet`, `spot` | The place, from large to small |
| `manufacturer` | The brand |
| `model_number`, `part_number` | |
| `piece` | The number of the piece: 1, 2, 3 |
| `serial_number` | |
| `low_stock_at` | Warn at this total or below |
| `notes` | |
| `piece_description` | About this one piece |
| `extra` | Extra details of the category: `Warranty until: 2027-01-31 \| Size: L` |
| `owner` | A username or a name, for personal things only. Empty for the company's |

## How rows are read

- Rows with the same category, name, brand, model number and part number are one model.
- A row with a `piece` or a `serial_number` is **one piece**. Any other row is **an amount** in one place.
- If something is in two places, give it two rows.
- **If it already exists, its quantity at that place is replaced, not added.** So you can import a corrected file again. Columns that you leave empty change nothing.

A file can have 20,000 rows and be 5 MB. Files that were exported by version 1.3 still work.

## Export

Filter the catalogue as you like and select **Export**. You get exactly what it shows, in the same columns as the import. You can change it in Excel and import it again.

An export has names and serial numbers in it, so be careful where you keep it. It isn't a backup: photos, files and history aren't in it. See [Backups](../administration/backups.md).
