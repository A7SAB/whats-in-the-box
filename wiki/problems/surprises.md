# Behaviour that may surprise you

[Wiki](../README.md) › Troubleshooting

No program does what everybody expects. This page lists where What's in the Box may behave differently than you think. We found these while testing the application for this manual. They are described as they are in version 1.7, not as they should be.

**None of them loses data.** But knowing them saves you a search.

## Places have three levels, not four

A room, something in the room, and something in that. If you have a room, a cabinet, a shelf **and** a box, you have to combine two of them.

**What to do:** [What if you have room, cabinet, shelf and box?](../concepts/locations.md#what-if-you-have-room-cabinet-shelf-and-box) shows two ways that work well.

## Archiving a cabinet doesn't archive its boxes

The application checks whether something is in the cabinet itself. It doesn't mention boxes that are in the cabinet. After you archive or delete the cabinet, they are still active, and still have its name.

**What to do:** start with the boxes. If it has happened already, restore the cabinet. If you deleted it, add it again with the same name.

## An import creates categories that are only counted

If you let an import create missing categories, all of them are **only counted**, even if the rows have serial numbers. The imported rows do become pieces. But when somebody adds another device in this category, it becomes an amount.

**What to do:** create categories for devices before the import, or change **How things are followed** straight after it. If you can change the file, write `pieces` in the column `tracking`.

## A lent piece in an import gives a misleading message

A row says that a laptop is in the box, but Sara has it at the moment. The message is “… is one piece, so there can only be 1. Add the others as pieces of their own.” It doesn't mention Sara.

**What to do:** record the return first, or write `0` as the quantity.

## You choose the file twice for an import

**Check the file** doesn't keep the file. To import it afterwards, you have to choose it again.

**What to do:** nothing. It also gives you the chance to choose the corrected file.

## A damaged inventory backup gives a general error

If a `.zip` backup is damaged on the inside, you see “Something went wrong”, instead of “This is not an inventory backup, or it is damaged.” On the command line, you see a long error text.

**What to do:** use another copy. Nothing has changed.

## The menu has two names

Standard Users see **Manage** in the menu. Everybody with administrative access, which includes Inventory Managers, sees **Administration** in the same place. The pages behind it are the same, but each person sees only those that they may use.

## Some weak passwords are accepted

The application refuses passwords that are short, only digits, on a list of common passwords, or mostly the username. A repeated word such as `passwordpassword` isn't on the list, so it is accepted.

**What to do:** use unrelated words, and turn on [two-step sign-in](../everyday/signing-in.md#turn-on-two-step-sign-in).

## A warning looks at all places together, until you say otherwise

You get a warning when the **total** is low. If Box A-01 is empty, but there are 30 in another box, there is no warning.

**What to do:** if a box should never be empty, choose **One place** in the [settings of the model](../inventory/model-settings.md#say-when-it-runs-low).

## The number of one version does nothing

You type **Warn at or below** for the black filament, and no warning comes. The settings of the model say **Everything together**, so only the total counts. The page of the version doesn't mention this.

**What to do:** choose **Each version** under **What to count**.

## Adding a version that exists already looks like a success

If you add “Black” and it is there, you see “Added the version “Black”.” Nothing is added, and you don't have it twice.

**What to do:** nothing.

## A choice that you remove comes back

You take “Pink” out of the choices of the attribute **Color** in one model, and save. It is still offered. Attributes and their choices are shared by all models, and removing a choice in one of them has no effect. There is no page yet on which to tidy the shared list.

**What to do:** ignore it. Check the spelling before you add a new choice.

## Giving an old record a version can leave two of the same

A record from before the model had versions gets “Black”, and there is another record that is black. The two aren't joined. You then see the same version, with the same condition, twice.

**What to do:** take the amount out of one of them, add it to the other, and delete the empty one.

## A date that makes versions gives no warning

If the attribute that makes versions is a date, the application doesn't warn you before that date.

**What to do:** use [batches](../inventory/model-settings.md#coming-back-expiry-dates-and-checks) for expiry dates. They do warn.

## Without JavaScript, some comfort is missing

If JavaScript is off in your browser, everything still works. But a picture that you chose in a form is lost when you add a row to the settings, and **Delete** in the list of templates doesn't ask first.

**What to do:** add all rows first, and choose the picture last.

## Nobody gets a message

The application sends no reminder for overdue things, no warning about low stock or expiry dates, and no alarm when a backup fails. You see all of this only on the dashboard, on the page Backups, and in `./inventoryctl health`.

**What to do:** look at the dashboard at a fixed time each week.

## The words are in English

You can type names and notes in any language, also from right to left, and they print correctly. The buttons and messages are only in English.

## Did you find another one?

Tell us in an [issue](https://github.com/A7SAB/whats-in-the-box/issues): what you did, what you expected, and what happened. Please leave out names, serial numbers and addresses of your organisation.
