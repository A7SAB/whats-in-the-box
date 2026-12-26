# Change quantities and move stock

[Wiki](../README.md) › Manage the inventory

A number in the inventory is right as long as everybody records what they do. This page is for the daily work that keeps it right: adding a delivery, moving things to another box, marking some as opened or broken, and noticing in time that something runs low.

**You need** the permission “Change quantities and move stock”. All roles have it, except View Only.

## The page of a counted item

![The page of the Ethernet cable: total, amounts for each place, and the actions](../../docs/images/manual-counted.png)

- **1** The total. The inventory calculates it from the places below.
- **2** **Take** lowers the number of one place, and **Add** beside it raises it.
- **3** Lend some to a person who brings them back.
- **4** Move some from one place to another. The total stays the same.
- **5** Follow each one separately from now on.
- **6** What the inventory does with this model, such as when it warns: [Settings of a model](model-settings.md).

## Which action do you need?

| What happened | Use | Not |
| --- | --- | --- |
| A delivery arrived | **Add** | |
| Somebody used some up | **Take** | |
| You carried some to another box | **Move to another location** | Take and then Add: the history then looks like a loss and a delivery |
| You counted, and the number is different | [**Check**](../everyday/scanning.md#check-what-is-really-there), by scanning the box | Add or Take: the history then says something that didn't happen |
| Some are opened, or broken | [**Did some change?**](#change-the-condition) | Take: they are still there |
| Somebody borrows some | **Borrow some, or give them to somebody** | Take: nobody will be asked to bring them back |

## Add or take an amount

1. Open the item.
2. Beside the place, type how many.
3. Select **Take** or **Add**.

Type how many you add or take, not the new total. To keep some in a new place, select **Add stock somewhere else**.

If a model has versions or batches, each has its own page and its own amounts. Look at the name at the top, such as “PLA filament, Black”, before you add. For another color, use [**Add more**](adding-items.md#add-more-of-something-you-have).

Pieces don't have an amount. To have more of them, use [**Add more**](adding-items.md#add-more-of-something-you-have) on the page of the model.

## Change the condition

This works for things with [condition labels](../concepts/versions-and-conditions.md#condition-labels-how-something-is-now), such as “Unused” and “Used”.

**Some of a larger number.** Omar has three black spools that are unused, and opens one:

1. He opens the item, **PLA filament, Black**.
2. Under **Did some change?**, he types `1`. If they are in several places, he also chooses where.
3. He selects the new label, **Used**.

![The page of the black filament, with its condition, and the question “Did some change?”](../../docs/images/manual-condition.png)

- **1** The version is a part of the name.
- **2** This page is about the unused ones.
- **3** The others, with a link to their page.
- **4** How many changed, and what they are now.

**What you see:** “1 marked “Used”.”

**What changed:** there are two unused spools, and one more used one. The total is the same. If you select a label for all of them, the page stays the same, and only its label changes.

**A single piece,** or something with only a label: select the new label under **How is it now?**. You see, for example, “Marked “None”.”

**A label that stops taking,** such as “To be repaired”: nobody can take it until somebody gives it another label. The page says “It is marked “To be repaired”, so nobody can take it now.”

## Move something to another place

**An amount.** Omar fills up Box A-01 with 5 cables from Box A-02:

1. Open the cable, and select **Move to another location**.
2. Under **From**, choose Box A-02. Under **To**, choose Box A-01.
3. Type `5`, and select **Move**.

**What you see:** “Moved 5 to Equipment room, Cabinet A, Box A-01.”

**What changed:** Box A-01 has 8, Box A-02 has 15, and the total is still 35.

**A piece.** Do the same, without an amount. With a phone in your hand it is faster to scan the new box, select **Put**, and choose the piece. It leaves the old place by itself.

> [!WARNING]
> That faster way is for pieces only. For counted things, **Put** adds to the total. If you put 5 cables in the new box this way, the inventory believes that you own 5 more.

**A whole box.** Don't move the contents. [Move the box](locations.md#move-a-box-to-another-cabinet) to its new cabinet. Everything in it comes along.

**Several things from one place.** Open the place on the page Locations, and [move what you tick](locations.md#move-the-items-in-a-place).

## Be warned when something runs low

1. Open the item and select **Edit**.
2. Open **More about this model**.
3. Under **Warn when the total is at or below**, type the number at which you want to order, such as `10`.

At 10 or fewer, the model gets the mark **Low**, and appears under [**Needs attention**](needs-attention.md), which is also on the dashboard. From there you can make a shopping list.

**The total of what?** Usually of all places. In the example, Box A-01 has only 3 of the 2 m cable. There is no warning, because there are 35 in total. You can choose something else in the [settings of the model](model-settings.md#say-when-it-runs-low):

- **Each version** warns when there is one red spool left, although there are nine others.
- **One place** warns when Box A-01 is nearly empty, and says from which box you can refill it.

Things with only a label need no number. They run low when somebody says so.

Choose the number so that you still have enough until the delivery arrives. If you use 5 a week and delivery takes two weeks, 10 is the minimum.

The application doesn't send a message when something runs low. Somebody has to look at the dashboard. An administrator can turn off all of these warnings under [Settings](../administration/settings.md).

## Split an amount into pieces

You recorded “5 pcs” of a laptop, and now want to know who has which:

1. In the [settings of the model](model-settings.md), choose **Each piece, such as switches and laptops**. If all things in the category should be pieces, change [the category](../administration/categories.md#how-things-are-followed) instead.
2. Open the item, and select **Split into pieces**. The button says how many there will be.
3. Confirm.

**What you see:** “Split into 5 pieces.” Each piece has its own number, in the place where it was.

There is no single step back, so look at the number first. If the category requires serial numbers, make them optional first, because the new pieces don't have any.

## When it isn't possible

In all of these cases, no number changes.

### You move more than there is

**What you try:** you move 9 cables out of Box A-01, which has 3.

**What you see:** “There are only 3 at Equipment room, Cabinet A, Box A-01, so you can't move 9.”

**Why:** otherwise the box would have −6 cables. The application moves everything that you asked for, or nothing.

**What to do:** move 3. If there really are 9 in the box, count it with **Check** first, and then move them.

### Other messages

| Message | Cause | What to do |
| --- | --- | --- |
| “There are only 3 at Equipment room, Tall shelf, so you can't change 9.” | You give another condition to more than there are | Type a smaller number |
| “This label means that there is nothing left. Take them out instead.” | You chose a label such as “None” for things that are still counted | Use **Take** |
| “Choose the place.” | Some changed, and they are in several places | Say in which one |
| “Choose two different locations.” | **From** and **To** are the same | Change one of them |
| “Choose both locations and enter a whole number above zero.” | A field is empty, the number isn't valid, or somebody archived the place in the meantime | Reload the page, and fill in everything |
| “Choose a location and enter a whole number above zero.” | You typed 0, a decimal or a word | Type a whole number. For half a metre, choose centimetres as the unit |
| ““FortiGate 60F #1” is one piece, so there can only be 1. Add the others as pieces of their own.” | You tried to raise the number of a piece | Use **Add more** on the page of the model |
