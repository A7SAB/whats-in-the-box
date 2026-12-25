# What a message means

[Wiki](../README.md) › When something goes wrong

Most messages say what to do next. These are the ones that raise questions.

## Everyday use

| Message | What it means |
| --- | --- |
| There are only 2 … so you can't take 5 | The inventory thinks there are fewer than you see. [Check](../everyday/scanning.md#check) the shelf to correct it, then take |
| This is already back, or with somebody else | A colleague was quicker. Reload the page |
| Only the person who has it or an inventory manager can give it to somebody | Select **I have it now** if it was given to you |
| … belongs to …, so only they or an inventory manager can do this | It is a [personal thing](../everyday/my-items.md#my-own-things) |
| The contents changed while you were counting | Somebody put something in or took it out. Count again |
| You don't have access to this | Your account may not open this page. Ask an administrator |
| This form has expired | The page was open for too long. Go back, reload it, and send it again |
| Something went wrong | Try again. If it keeps happening, tell an administrator what you did and at what time |

## Running the inventory

| Message | What it means |
| --- | --- |
| Someone else changed this item while you were editing it | Your change isn't saved, so that theirs isn't lost. Open the item again and repeat yours |
| Someone still has 1 of this. Record the return before archiving it | [Put it back](../everyday/taking-and-putting-back.md#put-something-back) first. If it is lost, a manager can [close it](../administration/who-has-what.md#lost-or-broken) |
| … is one piece, so there can only be 1 | To have more, open the model and select [Add more](../inventory/adding-items.md#more-of-something-you-have) |
| … still has items in it | Move or archive what is in the place or category first |
| … is used by items, so it can't be deleted | Archive it instead |
| … requires serial numbers. Make them optional before splitting | Change that in the [category](../administration/categories.md#what-people-are-asked-for), split, then fill in the numbers |

## Import

| Message | What it means |
| --- | --- |
| This is an Excel workbook, or: This file isn't UTF-8 | In Excel, choose Save As and pick “CSV UTF-8” |
| Missing columns, or: Unknown columns | The headings are different from [the template](../inventory/import-and-export.md#the-columns) |
| … doesn't exist yet | Check the spelling. If it is right, tick “Create missing categories, groups and locations” |
| … is followed piece by piece. Say which piece this is | Fill in the column `piece` or `serial_number` |

## Labels and email

| Message | What it means |
| --- | --- |
| These codes point to 192.168.… | Set a name [before you print](../administration/settings.md#address) |
| With a QR code it must be at least 14 mm | Phones can't read a smaller one. Turn the code off for a narrower strip |
| Reports can only go to: … | Your administrator allows only certain domains |
