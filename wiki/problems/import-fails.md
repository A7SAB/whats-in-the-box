# An import fails

[Wiki](../README.md) › Troubleshooting

An import checks the whole file first. If it finds a single problem, it imports nothing. So a message never means that half of your list is in the inventory.

Below, each message with its cause and a solution. [CSV columns](../reference/csv.md) describes the format, and [Import and export](../inventory/import-and-export.md) has the steps.

## The file can't be read at all

| Message | Cause | What to do |
| --- | --- | --- |
| This is an Excel workbook. In Excel, choose Save As and pick “CSV UTF-8”. | You chose the `.xlsx` file | In Excel, choose Save As, and *CSV UTF-8 (Comma delimited)*. Then choose that file |
| This file isn't UTF-8. … | It was saved as plain “CSV”, so letters such as é or ü would be wrong | Save it again as CSV **UTF-8** |
| The submitted file is empty. | Nothing is in it | Did Excel save another sheet? Only the sheet that you see is saved |
| Missing columns: category, room. Download the template to see the expected layout. | The first row doesn't have the names of the columns, or they are spelled differently | Compare your first row with the template. Remove a title above it |
| Unknown columns: colour. | A column that the application doesn't know | Remove it, or put its content in `notes` or `extra` |
| The file has no rows to import. | Only the first row is there | Add your rows |

## Problems in a row

The number is the row in Excel. Row 1 has the names of the columns.

### Category “Video” doesn't exist yet

*“Row 2: Category “Video” doesn't exist yet. Create it first, or import with “create missing” turned on.”*

**Is it a typing mistake?** Correct it in the file. **Is it new?** Create the category first, so that you can decide how its things are followed. Or tick **Create what is missing, such as categories, locations and versions**. The messages call this box “create missing”. The same message exists for groups and locations.

### Quantity: “ten” is not a whole number

*“Row 3: quantity: “ten” is not a whole number.”*

Write `10`. A quantity can't have a decimal, a unit or a thousands separator: `1000`, not `1,000 pcs`.

### This field is required

*“Row 5: room: This field is required.”*

`name`, `category`, `quantity` and `room` can't be empty. For something with only a label, `quantity` can, if you fill in `condition`. If you copied rows from a sheet with merged cells, only the first of them has the value. Fill in the others.

### The serial number exists already

*“Row 4: serial number: Serial number FGT60F-EXAMPLE-01 is already recorded for “FortiGate 60F #1”.”*

The same device is in the inventory under another name, brand or category, so the application doesn't recognise it as the same. Search for the number, and use the same name and category in the file.

### Say which piece this is

*“Row 2: “FortiGate 60F” is followed piece by piece. Say which piece this is, in the column “piece” or “serial_number”.”*

The model exists, and has pieces. The row has only a quantity, so the application can't know which piece you mean. Write one row for each piece, with its number or serial number.

### There can only be 1

*“Row 2: “ThinkPad T14 #1” is one piece, so there can only be 1. Add the others as pieces of their own.”*

There are two possible causes:

- The quantity is higher than 1. Write one row for each piece.
- **Somebody has it at the moment.** With quantity 1, it would be in the box and with that person. Write `0`, or record the return first. The message doesn't mention this case.

### An extra detail that the category doesn't have

*“Row 6: extra: “Colour: red” isn't a detail of the category “Laptops”. Write it as “Name: value”, and add the name to the category first.”*

Add the detail under [Categories](../administration/categories.md#extra-details), or correct its name.

### A model with versions

*“Row 2: version: Say which version of “PLA filament” this is.”*

The model has colors, sizes or other versions, and each has its own count. Fill in the column `version`, such as `Black`.

*“Row 2: “PLA filament” has no version “Orange” yet. Add it first, or import with “create missing” turned on.”*

**Is it a typing mistake?** Correct it. **Is it new?** [Add it](../inventory/versions.md#list-one-that-you-dont-have-yet), or tick the box.

### Several amounts of the same thing

*“Row 2: There are several amounts of “PLA filament”. Say which one this is, in the columns “version”, “condition”, “batch” and “expires”.”*

This usually happens with a file from before version 1.7. In the inventory, there are now used and unused spools, and the file says only “PLA filament, 5”. The application doesn't guess. Make a new export, and work with that file, because it has the new columns.

### A condition, a batch or an attribute that the model doesn't have

| Message | What to do |
| --- | --- |
| “PLA filament” has no condition label “Dusty”. Change that in its settings first, or import with “create missing” turned on. | Use a label that it has, or [add this one](../inventory/model-settings.md#condition-labels) |
| … has no condition labels yet. Add them in its settings first. | The same. Ticking the box doesn't help here, because everything that exists would then get your label |
| … doesn't keep batches. Change that in its settings first, … | Turn on **Keep batches apart** in the settings of the model |
| The attribute “Length” doesn't exist yet. Add it to an item first, or import with “create missing” turned on. | Correct the name, or tick the box |
| … “Color” isn't the same for all of …, so it doesn't belong in this column. | A color that makes versions belongs in `version`, not in `attributes` |

### A value that can't be right

| Message | What to do |
| --- | --- |
| tracking: “each” isn't one of: label, counted, pieces. | Use one of these three words |
| expires must be a date such as 2027-03-31. | Write the year first. In Excel, format the column as *Text*, or Excel changes it back |
| “Do not have” means that there is nothing, so the quantity has to be 0. | Write `0`, or another condition |
| attributes: Write “PLA” as “Name: value”, for example “Color: Green”. | Write `Material: PLA` |

### More cells than columns

*“Row 7: has more cells than there are columns.”*

A text contains the separator. “Ethernet cable Cat6, 2 m” has a comma, so it needs quotation marks: `"Ethernet cable Cat6, 2 m"`. Excel adds them when it saves the file. An editor doesn't.

### Stopped after 50 problems

Fix the first few, and check again. Often one cause, such as a wrong column, leads to all of them.

## It worked, but the result isn't what you wanted

| What you see | Cause | What to do |
| --- | --- | --- |
| Quantities are lower than before | The number in the file **replaces** the number in that place | Correct the file, and import it again |
| There are two similar boxes, such as “Box A-02” and “Box A02” | A different spelling, with the box for creating what is missing ticked | Move the contents, and delete or archive the wrong box |
| A model has two similar labels, such as “Used” and “used up” | The import created the second one | Change the condition of those things, and remove the label in the [settings](../inventory/model-settings.md) |
| Devices in a new category are taken like cables | A category that an import creates is **only counted** | Change it to [piece by piece](../administration/categories.md#how-things-are-followed). What came in with a serial number is already a piece |
| Characters such as Ã© instead of é | The file was already damaged before the import | Start from the original Excel file, and save it as CSV UTF-8 |
| Serial numbers such as `1.23E+11` | Excel turned them into numbers | In Excel, format the column as *Text*, paste the numbers again, and save |

**If much of it is wrong,** an administrator can [restore the inventory](../administration/backups.md#restore-a-part) from before the import.
