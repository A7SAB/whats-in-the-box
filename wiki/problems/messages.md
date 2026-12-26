# What a message means

[Wiki](../README.md) › Troubleshooting

This page lists the messages of the application, in the words that you see on the screen. Press **Ctrl+F** (or **Cmd+F** on a Mac), and type a few words of yours.

**A message in red means that nothing was saved.** The application checks first, and changes something only when everything is right. You can correct it and try again without fear of doing it twice.

## On any page

### “You don't have access to this”

**Cause:** your role doesn't include what you tried. Perhaps a colleague sent you the address of a page that only they may open.

**What to do:** tell an administrator what you wanted to do. They find the permission in the table [Which page needs which permission](../reference/permissions.md#which-page-needs-which-permission).

### “This page doesn't exist”

**Cause:** the thing was deleted, or a part of the address is missing.

**What to do:** search for its name. If it is gone, an administrator can look in the [audit log](../administration/audit-log.md) who deleted it.

### “This form has expired”

**Cause:** the page was open for a long time, or you signed out and in again in another tab. The application protects you from forms that others send in your name, and can no longer be sure that this one is yours.

**What to do:** go back, copy long texts out of the form, reload the page, and fill it in again.

### “Something went wrong”

**Cause:** an error in the application. This shouldn't happen.

**What to do:** try once more. If it happens again, tell an administrator **what you did and at what time**.

**For administrators:** the details are in `docker compose logs web --since 1h`. One known cause is a damaged [inventory backup](backup-fails.md#something-went-wrong-while-you-check-a-file). For anything else, please [report it](https://github.com/A7SAB/whats-in-the-box/issues), without names or serial numbers.

### “Confirm it's you”

**Cause:** none, this isn't an error. You are on a phone that stays signed in, and want to do something with greater consequences.

**What to do:** type your password.

## Taking, putting and checking

| Message | Cause | What to do |
| --- | --- | --- |
| There are only 3 at …, so you can't take 5. | The place has fewer than you want, according to the inventory | Take 3, and the rest elsewhere. Do you see 5? Use [**Check**](../everyday/scanning.md#check-what-is-really-there) first |
| There are only 0 of “FortiGate 60F #1” at …, so you can't take 1. | It isn't in this box any more, and your page is old | Reload. Its own page says where it is |
| There is no “ThinkPad T14 #1” in stock to take. | Somebody has it | Ask for it. If it was handed to you, select **I have it now** |
| Enter how many you are taking. | You typed 0, or nothing | Type a number |
| Enter a whole number. | A word or a decimal | Type `2`, not `2.5` or “two” |
| Which ones? Tick what you are taking first. | Nothing is ticked | Tick it |
| Choose what it is for. | The reason is missing | Choose one |
| This date is in the past. | The day when it comes back must be today or later | Correct it, or leave it empty |
| This can't be undone any more. Use Put instead. | More than ten minutes have passed | Put it back in the normal way |
| This is already back, or with somebody else. | A colleague was faster | Reload the page |
| “ThinkPad T14 #3” belongs to Tom Becker, so only they or an inventory manager can do this. | It is a [personal thing](../everyday/my-items.md#things-of-your-own) | Ask Tom |
| Someone just changed Ethernet cable Cat6, 2 m. Count it again. | Somebody took or put something while you counted. Nothing of your check was saved | Look at the new numbers, and count again |
| The contents changed while you were counting. Check again. | The same | The same |
| “Crimping tool” is marked “To be repaired”, so it can't be taken now. | Its [condition label](../concepts/versions-and-conditions.md#condition-labels-how-something-is-now) stops taking | Take another one. If it is repaired, select the new label on its page |
| There are only 3 at …, so you can't change 9. | You give another condition to more than there are | Type a smaller number |
| Enter how many. | You selected a label under **Did some change?** without a number | Type how many changed |
| Choose the place. | They are in several places | Say where some changed |
| This label means that there is nothing left. Take them out instead. | A label such as “None”, for things that are counted | Use **Take** |
| This place is archived, so nothing can go in or out. | The box isn't used any more | Use another box, or have it restored |

## Adding and editing

| Message | Cause | What to do |
| --- | --- | --- |
| Serial number … is already recorded for “FortiGate 60F #2”. | Each number exists only once | Search for it. Usually somebody has added the device already |
| The same serial number is in the list twice. | Scanned twice | Remove one |
| You entered 3 serial numbers for 2 pieces. | The numbers don't match | Correct one of them |
| “Cables” is only counted, so it has no serial numbers. | Counted things have none | Clear the field |
| Serial number is required in “Firewalls”. Enter one for each piece, each on its own line. | The [category](../administration/categories.md#what-people-are-asked-for) asks for it | Fill it in |
| “Firewalls” always needs the serial numbers. Enter one on each line. | The same, and you entered none | Fill them in |
| Choose where they are. Say how many. | A place or a quantity is missing | Fill it in. Everything else that you typed is still there |
| Say the length. | This [detail](../inventory/adding-items.md#as-many-details-as-you-need) is always asked | Select an answer, or **Another** |
| “Length” is there already. | You added a detail that this item has | Answer the question above |
| There is one with these details already. | You gave one the details of another one | [Change it on the page Edit](../inventory/versions.md#correct-a-detail) instead |
| There are still 2 records of this, so it can't be deleted. | It has a history | Leave it, or delete its records first |
| You can add up to 200 pieces at a time. | | Add them in several rounds |
| “FortiGate 60F #1” is one piece, so there can only be 1. Add the others as pieces of their own. | A piece is always one | Use **Add more** on the page of the model |
| Someone else changed this item while you were editing it. | Two people at the same time. Yours wasn't saved | Open it again, and redo your change |
| There are only 3 at …, so you can't move 9. | Not enough in the place that you move from | Move fewer, or check the box first |
| Choose two different locations. | From and to are the same | Change one |
| Sara Haddad still has 1 of this. Record the return before archiving it. | It isn't back yet | Put it back. If it is lost, a manager can [close it](../inventory/who-has-what.md#something-is-lost-or-broken) |
| Use a JPEG, PNG or WebP image, or a PDF. | Another kind of file | Save it as one of these |
| This file is too large. The limit is 10 MB. | | Make it smaller |

[Settings of a model](../inventory/model-settings.md#when-the-settings-are-refused) has the messages about attributes, condition labels and alerts, and [Colors, sizes and other versions](../inventory/versions.md#combine-models-into-one) those about combining.

## Places, categories, groups and users

| Message | Cause | What to do |
| --- | --- | --- |
| There is already a “Box A-03” in …. | The same room, cabinet and name. The message says if it is archived | Use another name, or restore that one |
| … still has items in it. Move or archive them first. | You can only archive a category that is empty | Empty it |
| Choose a place first. | You didn't say where the places or items go | Choose one from the list |
| … can't be deleted, because the records of items still need it. | Something was borrowed from there, or that place is the last one an item had | Archive it instead |
| There are other places in Cabinet A, so that can only go straight into a room. | There are only [three levels](../concepts/locations.md#three-levels) | Move its boxes first |
| There is already a category with this name. | Capitals make no difference | Use another name |
| Some items in this category have no serial number, or share one. Correct them first. | You want to require serial numbers | Filter by **Serial number: Missing**, and fill them in |
| “Drones” is used by templates, so it can't be deleted. Move those templates first, or archive it instead. | You delete a category with [templates](../administration/templates.md) | Give them another category, or delete them |
| There is already a template with this name in this category. | Capitals make no difference | Use another name |
| This is the last active administrator. | Nobody could manage the system any more | Make another administrator first |
| You can't change your own role or permissions. | Nobody can promote themselves | Ask another administrator |

## Import, reports, labels and email

| Message | Cause | What to do |
| --- | --- | --- |
| Nothing was imported. Fix these in your file and try again. | At least one row has a problem | See [An import fails](import-fails.md) |
| Which items? Tick them in the list first. | A report, labels or groups for nothing | Tick something, or use **Report on all of these** |
| Tick at least one item first. | The same, in a browser without JavaScript | The same |
| Reports can only go to: … | An administrator allows only some domains | Use an address there |
| Email isn't set up on this server. | | Save the PDF, and attach it yourself |

## Signing in, backups and settings

These have pages of their own: [I can't sign in](cannot-sign-in.md), [A backup or restore fails](backup-fails.md), and [Settings](../administration/settings.md#address).
