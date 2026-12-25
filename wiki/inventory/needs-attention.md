# What needs attention

[Wiki](../README.md) › Manage the inventory

What ran out? What should be ordered this week? Which paste expires soon? The page **Needs attention** collects everything that somebody should do something about. Look at it once a week, and you don't have to walk along the shelves.

**You need** no permission to look at it. For the shopping list, you need “Make reports and export to CSV”.

## Open it

The dashboard has a part **Needs attention**, with the number of things in each group. Select a line, or **See everything**.

![The page Needs attention, with things to buy, to refill, and to repair, and dates](../../docs/images/manual-needs-attention.png)

## What is on it

| Part | What is there | What to do |
| --- | --- | --- |
| **We don't have this** | It ran out. Things that are all in use aren't here, because they come back | Order it, or archive it if you don't need it any more |
| **Buy** | It is at its number or below, and there isn't enough anywhere else. Or somebody gave it a label that means “running low” | Order it |
| **Refill** | One place is low, but there is more in another. The page says from where to where | Carry some over, and record it with **Move to another location** |
| **Can't be used now** | Its condition label says that nobody can take it, such as “To be repaired” | Repair it, and change the label. Or archive it |
| **Dates** | A batch, a warranty or another date comes near, or has passed | Use it first, replace it, or extend the contract |
| **Not checked for a long time** | Nobody checked it for as many days as its settings allow | Scan the box, and select **Check** |

A part without anything isn't shown. If nothing is left, you see “Everything is fine”.

**Why is something here?** Because of the [settings of its model](model-settings.md#say-when-it-runs-low). Nothing appears by itself, except what ran out completely. So a new inventory has an empty page until you say what is important.

> [!NOTE]
> Things that belong to a person are only shown to that person and to inventory managers.

## Example: read a line

*PLA filament, White. 1 left, warns at 1.*

Omar walks to the shelf, and there are **two** white spools. Is the number wrong? No: one of them has the label **Used**. In the settings of the filament, “Used” doesn't count for the low alert, because an opened spool doesn't help when you start a long print. So the page says 1.

## Example: refill a box

Box A-01 should always have at least 5 cables, because people take them from there. Its number says 3, and Box A-02 has 20.

**What the page shows:** under **Refill**, the cable, with the boxes that have more, and Box A-01 with “3 left, warns at 5”.

1. Omar carries ten cables from Box A-02 to Box A-01.
2. He opens the cable, selects **Move to another location**, and records the 10.

**What changed:** Box A-01 has 13, and the line is gone. Nothing was ordered, because there were enough.

To get this, set **What to count** to **One place**. With **Everything together**, 35 cables are enough, and nobody would notice the empty box.

## Make a shopping list

1. On the page **Needs attention**, select **Shopping list**.
2. Select **Open to print**, **Save PDF** or **Share**. To calculate with it, select **Save as CSV**.

The list has “everything that ran out or runs low, and that can't be refilled from another place”, with a box to tick. If your administrator has [set up email](../server/email.md), you can send it from there.

It has no prices, and it doesn't order anything. Those are decisions for people.

## When something isn't there

| You expect… | The reason may be | What to do |
| --- | --- | --- |
| A warning for something that is nearly empty | It has no number to warn at | Set it in the [settings](model-settings.md#say-when-it-runs-low) |
| A warning for one color | The alert looks at everything together | Choose **Each version** |
| A warning for one box | The same | Choose **One place** |
| A warning for a color that you never had | A version without any record is never low | Add the first ones |
| Any warning about low stock | An administrator turned them off with **Show low-stock warnings** | Ask them |
| A date of a batch | The model has no number of days | Fill in **Warn this many days before a batch expires** |

**Nobody gets a message.** The application doesn't send an email when something runs low or expires. Somebody has to look.
