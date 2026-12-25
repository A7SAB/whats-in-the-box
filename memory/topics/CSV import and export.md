---
kind: topic
tags: [topic/inventory]
---

# CSV import and export

Export and import use the same columns, so a file can go out, be changed and come back. Code: [inventory.csv_io](../code/inventory.csv_io.md).

- **All or nothing.** Every problem is listed with its row number, and nothing is saved until there are none. “Check the file” is the same, without saving.
- A row with a piece or serial number is one piece. Any other row is an amount in one place.
- Rows with the same category, name, brand and numbers belong to one model.
- For something that exists, the quantity in that place is *replaced*, and filled-in columns are updated.
- Each version, condition and batch has its own row. A file without those columns is refused for a model that has several, instead of guessing.
- The meaning of condition labels and the scope of an alert aren't in the file. The inventory backup has them.
- `owner` counts for new rows only.
- Files from 1.3, with `group` and `type`, still work.
- Cells that a spreadsheet would run as a formula get a `'` in front, which the import takes off again.

Imports go through the [services](../system/Services%20and%20the%20Actor.md) like everything else.
