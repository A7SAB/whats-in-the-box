# Import and export

[Wiki](../README.md) › Manage the inventory

Most inventories start in Excel. You can bring that list in, instead of typing everything again. You can also take the inventory out, change a hundred rows in Excel, and bring them back.

The files are in the format CSV, a plain table that every spreadsheet program can read and write.

**You need** “Import from CSV” or “Make reports and export to CSV”. All roles have both, except View Only.

## Import a list

```mermaid
flowchart TD
  A["Download the template"] --> B["Fill it in Excel, and<br/>save as CSV UTF-8"]
  B --> C["Choose the file, and<br/>select <b>Check the file</b>"]
  C --> D{"Problems?"}
  D -- "Yes: a list with row numbers" --> E["Correct them in Excel"]
  E --> C
  D -- "No" --> F["Choose the file again,<br/>and select <b>Import</b>"]
  F --> G["Everything is added<br/>in one step"]
```

1. Open the catalogue, and select **Import**.
2. Select **Download the template**, and open it in Excel.
3. Put your list in its columns. Only `name`, `category`, `quantity` and `room` must be filled in.
4. In Excel, choose **Save As**, and pick **CSV UTF-8**.
5. Back in the inventory, choose the file and select **Check the file**. Nothing is imported yet.
6. Correct what it finds, and check again.
7. When there are no more problems, **choose the file once more**, and select **Import**.

**Nothing is ever half imported.** If one row of a thousand has a problem, none is imported. You never have to find out which rows are in already.

### Example

Two firewalls, and cables in two boxes:

| name | category | quantity | room | cabinet | spot | serial_number |
| --- | --- | ---: | --- | --- | --- | --- |
| FortiGate 60F | Firewalls | 1 | Equipment room | Cabinet A | Box A-02 | FGT60F-EXAMPLE-01 |
| FortiGate 60F | Firewalls | 1 | Equipment room | Cabinet B | Box B-01 | FGT60F-EXAMPLE-02 |
| Ethernet cable Cat6, 2 m | Cables | 20 | Equipment room | Cabinet A | Box A-02 | |
| Ethernet cable Cat6, 2 m | Cables | 12 | Equipment room | Cabinet B | Box B-03 | |

- **Each piece has its own row**, with a serial number or a piece number.
- **An amount has one row for each place.**
- **Each color, size and condition has a row** as well, with the columns `version` and `condition`.
- Rows with the same name, category, brand and numbers become one model.

[CSV columns](../reference/csv.md) describes each column.

### Create what doesn't exist yet

Tick **Create what is missing, such as categories, locations and versions** if the file has new ones. Otherwise each unknown name is a problem. It also creates groups, attributes and condition labels, and lets a model keep batches if the file has some. Without the tick, an import never changes the settings of a model.

> [!WARNING]
> Check the spelling before you tick this. “Box A-02” and “Box A02” become two boxes. Import once **without** the tick and only check the file: the list of problems then shows every name that the inventory doesn't know.

> [!NOTE]
> A category that is created by an import is **only counted**, even if its rows have serial numbers. Those rows do become pieces, but a colleague who adds the next one gets an amount. So create categories for devices [before the import](../administration/categories.md), or correct **How things are followed** straight after it. Or say it in the file: `pieces` in the column `tracking` makes the new model one that is followed piece by piece.

### What happens to things that exist already?

> [!WARNING]
> **The quantity in the file replaces the quantity at that place. It isn't added.** If Box A-02 has 20 cables and the file says 5, there are 5 afterwards.

That makes it possible to export, correct and import again as often as you like. A column that you leave empty changes nothing, and things that aren't in the file stay as they are. An import never deletes anything.

## When an import is refused

![The import page after a check, with a list of problems and their row numbers](../../docs/images/manual-import-problems.png)

The heading says “Nothing was imported. Fix these in your file and try again.” (**1**) Below it is each problem, with the number of its row (**2**). Row 1 is the row with the column names, so the numbers are the same as in Excel.

The three most common:

| Message | What to do |
| --- | --- |
| “This is an Excel workbook. In Excel, choose Save As and pick “CSV UTF-8”.” | You chose the `.xlsx` file. Save it as CSV, and choose that file |
| “Missing columns: category, room. Download the template to see the expected layout.” | The first row must have the names of the columns, exactly as in the template |
| “Row 2: Category “Video” doesn't exist yet. Create it first, or import with “create missing” turned on.” | Correct the spelling, or tick the box |

[An import fails](../problems/import-fails.md) explains all the others.

## Export

1. In the catalogue, filter until you see what you want. Without a filter, you get everything.
2. Select **Export**.

You get a CSV file with the same columns as the import.

**Change many things at once.** Export, correct the brand in 80 rows in Excel, save as CSV UTF-8, and import the file. Keep the column `piece`, because it says which piece each row is.

> [!WARNING]
> An export has serial numbers, and the names of owners. Treat the file as carefully as the inventory. It also **isn't a backup**: photos, files, history and accounts aren't in it. See [Backups](../administration/backups.md).

If a text starts with `=`, `+`, `-` or `@`, the export puts an apostrophe in front of it. Otherwise Excel would treat it as a formula, and a manipulated name could do harm on your computer. When you import the file again, the apostrophe is removed.
