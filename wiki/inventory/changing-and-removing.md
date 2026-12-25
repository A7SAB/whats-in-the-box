# Edit, archive and delete

[Wiki](../README.md) › Manage the inventory

Names get corrected, serial numbers are found, and old devices leave. This page explains where to change what, and how to remove something without losing its history.

**You need** “Edit item details, photos and files” to change things, and “Archive and delete items” to remove them. Standard Users have both, unless your administrator changed that.

## Where do you change it?

Some details belong to the model, and others to one piece. If you change the model, you change all of its pieces.

| What you want to change | Where | Affects |
| --- | --- | --- |
| Name, brand, numbers, description, category, photo, low-stock warning | On the page of the model, **Edit** | All pieces |
| A length, color or size, the place and the quantity | On the page of the model, [**Edit**](#change-everything-on-one-page) | What you change |
| Which details there are, and which are always asked | On the page of the model, [**Edit**](#change-everything-on-one-page) | All of them |
| How it is followed, what it warns about, condition labels | On the page of the model, [**Settings**](model-settings.md) | All of them |
| A color or size, for everything that has it | On the page of the model, [**Edit** beside it](versions.md#correct-a-detail) | This version |
| How it is now, such as “To be repaired” | On the page of the item, by [selecting the label](quantities-and-moving.md#change-the-condition) | This piece, or some of an amount |
| Serial number, notes, extra details, groups, owner | On the page of the piece, **Edit** | This piece |
| The place | [**Move to another location**](quantities-and-moving.md#move-something-to-another-place) | This piece, or an amount |
| Groups of many things | [Tick them in the catalogue](groups.md#put-many-things-in-a-group) | What you ticked |

If there is only one piece of a model, or if it is only counted, everything is together under **Edit**.

![The page of a piece, with its details and its history](../../docs/images/manual-piece.png)

## Change everything on one page

On the page of an item that has several lengths, colors or pieces, **Edit** shows all of it:

- **The name**, and the number at which you want to be warned.
- **Details.** Tick **always ask** for what nobody may skip when they add more. Select **Add a detail** for something new.
- **What you have.** Every line has its own fields: the details, the location and the quantity. Correct them here, as many as you like, and save once.
- **Remove** takes a location off the list. Where you see “… is removed when you save.”, select **Undo** if it was a mistake. Nothing changes until you save.
- **Category, photo, brand and more.**

![The page Edit of a cable: its name, the details that are always asked, and a line for each length with its place and quantity](../../docs/images/manual-edit-item.png)

A changed quantity counts as a correction, and a changed location as a move. Both are in the history. With **More about this one** you reach the owner, the serial number and the notes of a line.

If there are more than 60 lines, the rest is on their own pages. If something is wrong, you see “Something isn't right yet. Look at the marked field.”, and nothing is saved until it is right.

### Two models are really one

Somebody added “Fortigate 60 F”, although “FortiGate 60F” exists. To join them:

1. Open the piece that is under the wrong name, and select **Edit**.
2. Under **Model**, choose the right one, and save.
3. Do this for each piece. Then open the wrong model, and delete it if it still exists.

If they are really two colors or lengths of the same thing, [combine them](versions.md#combine-models-into-one) instead. Each then keeps its own count.

### Two people edit at the same time

**What you try:** you save your changes, but a colleague saved theirs while your form was open.

**What you see:** “Someone else changed this item while you were editing it. Open it again to see their changes, then redo yours.”

**What changed:** nothing of yours. The changes of your colleague are saved. Without this check, yours would erase theirs, and nobody would notice.

**What to do:** copy any long text out of your form, open the item again, and redo what is still needed.

## Photos and files

- **A photo of the model** belongs under **Edit**, **Category, photo, brand and more**. It shows people what to look for.
- **A file of one item** belongs on the page of the item, under **Photos and files**: an invoice, a manual, a photo of damage.

JPEG, PNG, WebP and PDF work. A file can be 10 MB, unless your administrator changed the limit, and an item can have 12. The application removes the place where a photo was taken from the photo.

| Message | What to do |
| --- | --- |
| “Use a JPEG, PNG or WebP image, or a PDF.” | Save it in one of these formats. The application looks at the content of the file, so changing its name doesn't help. iPhones make HEIC photos: choose **Most Compatible** in the settings of the camera |
| “This file is too large. The limit is 10 MB.” | Make the photo smaller, or the PDF |
| “This image has too many pixels. Resize it and try again.” | Images can have 40 million pixels, such as 8000 × 5000 |

## Sort new things

When a colleague scans a box and puts in something that isn't in the inventory yet, it only has a name. It waits in the group **Unsorted**, and the dashboard says how many there are.

1. On the dashboard, select the message about unsorted things, and open one.
2. Select **Edit**. Give it a proper name and category. If the model exists already, choose it under **Model**.
3. Save. It leaves **Unsorted** by itself.

Do this once a week. A name like “black adapter” is easy to explain today, and impossible in three months.

## Archive or delete?

| | Archive | Delete |
| --- | --- | --- |
| **Use it for** | A device that you no longer have or use | Something that was added by mistake |
| **It leaves the lists** | Yes | Yes |
| **Its page, photos and files** | Stay | Are gone |
| **The history** | Stays, on its page and in the audit log | The audit log keeps that it existed, and who deleted it |
| **Can you undo it?** | Yes, with **Restore** | No |

**When you aren't sure, archive.** In two years somebody asks what happened to that firewall, and you can answer.

- To archive or delete, open the item and select the button.
- To see archived things, open the catalogue and select **Archived items** below the filters. Open one, and select **Restore**.

> [!CAUTION]
> Deleting can't be undone. The photos and files of the item are deleted with it. The only way back is to restore a [backup](../administration/backups.md) from before, and that also takes back everything else that people did since.

When you delete the last record of something that is only counted, its model goes too, with its settings and versions. A model of pieces stays, so that you can add new pieces to it.

**You ran out, and will buy it again?** Then don't delete it. With an amount of 0, it stays in the catalogue as **We don't have this**, with its place and settings, and it is on the [shopping list](needs-attention.md#make-a-shopping-list).

### Somebody still has it

**What you try:** you archive a laptop that Sara has.

**What you see:** “Sara Haddad still has 1 of this. Record the return before archiving it.” If you may not see names, it says “Someone”.

**Why:** otherwise Sara would have something that no longer exists, and could never return it.

**What to do:** put it back first. If it is lost or broken, a manager uses [**Close**](who-has-what.md#something-is-lost-or-broken), which ends the entry and archives the laptop in one step.

## Related subjects

- [Manage locations](locations.md#archive-or-delete-a-place) and [Categories](../administration/categories.md#remove-a-category) have rules of their own for removing.
