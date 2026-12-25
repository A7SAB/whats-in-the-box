# Behaviour that may surprise you

[Wiki](../README.md) › Troubleshooting

No program does what everybody expects. This page lists where What's in the Box may behave differently than you think. We found these while testing the application for this manual. They are described as they are in version 1.6.1, not as they should be.

**None of them loses data.** But knowing them saves you a search.

## Places have three levels, not four

A room, something in the room, and something in that. If you have a room, a cabinet, a shelf **and** a box, you have to combine two of them.

**What to do:** [What if you have room, cabinet, shelf and box?](../concepts/locations.md#what-if-you-have-room-cabinet-shelf-and-box) shows two ways that work well.

## Archiving a cabinet doesn't archive its boxes

The application checks whether something is in the cabinet itself. It doesn't mention boxes that are in the cabinet. After you archive or delete the cabinet, they are still active, and still have its name.

**What to do:** start with the boxes. If it has happened already, restore the cabinet. If you deleted it, add it again with the same name.

## An import creates categories that are only counted

If you let an import create missing categories, all of them are **only counted**, even if the rows have serial numbers. The imported rows do become pieces. But when somebody adds another device in this category, it becomes an amount.

**What to do:** create categories for devices before the import, or change **How things are followed** straight after it.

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

## A warning looks at all places together

You get a low-stock warning when the **total** is low. If Box A-01 is empty, but there are 30 in another box, there is no warning.

**What to do:** when you fill up a box, move things there from the others.

## Nobody gets a message

The application sends no reminder for overdue things, no warning about low stock, and no alarm when a backup fails. All three are only on the dashboard, on the page Backups, and in `./inventoryctl health`.

**What to do:** look at the dashboard at a fixed time each week.

## The words are in English

You can type names and notes in any language, also from right to left, and they print correctly. The buttons and messages are only in English.

## Did you find another one?

Tell us in an [issue](https://github.com/A7SAB/whats-in-the-box/issues): what you did, what you expected, and what happened. Please leave out names, serial numbers and addresses of your organisation.
