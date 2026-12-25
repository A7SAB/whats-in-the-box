# Change quantities and move stock

[Wiki](../README.md) › Manage the inventory

A number in the inventory is right as long as everybody records what they do. This page is for the daily work that keeps it right: adding a delivery, moving things to another box, correcting a mistake, and noticing in time that something runs low.

**You need** the permission “Change quantities and move stock”. All roles have it, except View Only.

## The page of a counted item

![The page of the Ethernet cable: total, amounts for each place, and the actions](../../docs/images/manual-counted.png)

- **1** The total. The inventory calculates it from the places below.
- **2** **Take** lowers the number of one place, and **Add** beside it raises it.
- **3** Lend some to a person who brings them back.
- **4** Move some from one place to another. The total stays the same.
- **5** Follow each one separately from now on.

## Which action do you need?

| What happened | Use | Not |
| --- | --- | --- |
| A delivery arrived | **Add** | |
| Somebody used some up | **Take** | |
| You carried some to another box | **Move to another location** | Take and then Add: the history then looks like a loss and a delivery |
| You counted, and the number is different | [**Check**](../everyday/scanning.md#check-what-is-really-there), by scanning the box | Add or Take: the history then says something that didn't happen |
| Somebody borrows some | **Borrow some, or give them to somebody** | Take: nobody will be asked to bring them back |

## Add or take an amount

1. Open the item.
2. Beside the place, type how many.
3. Select **Take** or **Add**.

Type how many you add or take, not the new total. To keep some in a new place, select **Add stock somewhere else**.

Pieces don't have an amount. To have more of them, use [**Add more**](adding-items.md#add-more-of-something-you-have) on the page of the model.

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

**A whole box.** Don't move the contents. [Edit the box](locations.md#move-a-box-to-another-cabinet), and change its cabinet. Everything in it comes along.

## Be warned when something runs low

1. Open the model and select **Edit model**. If there is only one of the model, the button is called **Edit**.
2. Open **More about this model**.
3. Under **Warn when the total is at or below**, type the number at which you want to order, such as `10`.

At 10 or fewer, the model gets the mark **Low**, and appears on the dashboard under **Running low**. There you can select **Make a report of these**, and you have a shopping list.

The warning looks at the total of all places. In the example, Box A-01 has only 3 of the 2 m cable. There is no warning, because there are 35 in total.

Choose the number so that you still have enough until the delivery arrives. If you use 5 a week and delivery takes two weeks, 10 is the minimum.

The application doesn't send a message when something runs low. Somebody has to look at the dashboard. An administrator can turn off all of these warnings under [Settings](../administration/settings.md).

## Split an amount into pieces

You recorded “5 pcs” of a laptop, and now want to know who has which:

1. Set the category to [piece by piece](../administration/categories.md#how-things-are-followed), if it isn't yet.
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
| “Choose two different locations.” | **From** and **To** are the same | Change one of them |
| “Choose both locations and enter a whole number above zero.” | A field is empty, the number isn't valid, or somebody archived the place in the meantime | Reload the page, and fill in everything |
| “Choose a location and enter a whole number above zero.” | You typed 0, a decimal or a word | Type a whole number. For half a metre, choose centimetres as the unit |
| ““FortiGate 60F #1” is one piece, so there can only be 1. Add the others as pieces of their own.” | You tried to raise the number of a piece | Use **Add more** on the page of the model |
