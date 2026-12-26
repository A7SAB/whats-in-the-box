# Take and return things

[Wiki](../README.md) › Everyday use

When you take a firewall or a laptop, the inventory remembers who has it, what for, and where it belongs. This takes ten seconds, and saves your colleagues a search. This page covers every way to take, return, and hand over.

You need the permission “Put, take and check by scanning a QR label” or “Change quantities and move stock”. All roles have both, except View Only.

## Three kinds of things

| | Things that are used up | Things that nobody counts | Things that come back |
| --- | --- | --- | --- |
| **On the page of a box** | **To use up** | **Nobody counts these** | **To use and put back** |
| **Examples** | Cables, pens, paper | Cable ties, cleaning wipes | Firewalls, laptops, tools |
| **You say** | How many | How it is now, such as **Running low** | Who it is for, and what for |
| **Afterwards** | The total is lower | The label is new | It is “in use”, and listed under **My items** |

The people who look after the inventory decided [which kind it is](../concepts/pieces-and-counts.md). You don't have to choose.

**Something that can't be taken** has a list of its own, **Can't be taken now**, with the reason beside it, such as “To be repaired”. If you try it anyway, you see ““Crimping tool” is marked “To be repaired”, so it can't be taken now.”

## Take something for yourself

1. Scan the box and select **Take**, or open the page of the item and select **Take**.
2. On the page of a box, tick what you take. On the page of an item, choose the place if it is in several.
3. Leave **Who is it for** on **Me**.
4. Choose **What for**: Daily work, Repair, Installation or Other. With **Other**, add a few words.
5. If you know when it comes back, select **Say when it comes back** and choose the date.
6. Select **Take what is ticked**, or **Take** on the page of an item.

**What you see:** “Took FortiGate 60F #1. You find it under “My items” until you put it back.”

**What changed:** the firewall is no longer available in Box A-02. It is listed as in use, and your colleagues see that it isn't in the box before they walk there.

## Take something for somebody else

Maya Lind has no account, and picks up a laptop for a trade fair. Omar records it:

1. Select **Take**, and choose **Somebody else**.
2. Choose the person from the list. If they don't have an account, type the name instead.
3. Answer **Is it coming back?**
4. Choose what for, and select **Take**.

The answer in step 3 matters:

| Is it coming back? | What the inventory does | Example |
| --- | --- | --- |
| **Yes** | It is *in use* by Maya. Omar sees it under **My items** as given by him, so that he can ask for it | A laptop for a trade fair |
| **No** | It is *given out* for good. It leaves the catalogue and the totals | A phone for a new branch |

> [!NOTE]
> Always type a name in the same way. “Maya Lind” and “M. Lind” become two people in the reports.

## Borrow some of a larger number

Sara needs 10 cables for an event, and will bring them back. **Take** would only lower the total, as if they were used up. Instead:

1. Open the page of the cable.
2. Select **Borrow some, or give them to somebody**.
3. Type `10`, and choose who, what for, and when they come back.
4. Select **Take**.

The 10 cables are now in use by Sara, and under her **My items**.

## Put something back

![Left: the page My items, with the buttons for returning. Right: the public page of a firewall](../../docs/images/manual-my-items-and-item-label.png)

Open **My items**. Beside each thing are three ways to end it:

- **Put back** (**1**) returns it to the place where it belongs. Use this if you put it back in the same box.
- **Somewhere else** (**2**) lets you choose another place. For several of the same, it is called **Some, or elsewhere**, and also lets you return only a part.
- **Give to somebody** (**3**) hands it to a colleague.

Or scan the box in front of you, select **Put**, and choose the thing at the top. The box that you scanned becomes its place.

**You found something that a colleague left somewhere?** Scan its label, or put it in any box. Anybody who may put and take can return anything, except personal things. You don't need to know who had it.

> [!WARNING]
> First put it back in the box, and then select the button. If the inventory says “available” and the box is empty, the next person searches for nothing.

## Hand it to a colleague

There is no need to go back to the box first.

- **You hand it over:** under **My items**, select **Give to somebody**, and choose the person.
- **You receive it:** scan its label or open its page, and select **I have it now**. You see “ThinkPad T14 #1 is now under your name.”

The previous entry ends, and a new one starts. The history keeps both names.

You can only pass on what you have, or what you gave out yourself. Managers can do it for everybody.

## Who can see that you have it

Everybody who is signed in sees *that* a thing is in use, since when, and where it belongs. **Your name and the reason** are only for you, the person who gave it to you, and people with the permission to see who has what, or to read the audit log. The others see “Used by someone”:

![The page In use as a Standard User sees it: another person's entry says “Used by someone”, the own entry has a name](../../docs/images/manual-in-use-standard.png)

Sara doesn't see who has the first thing (**1**), but she sees her own name with hers (**2**).

## When it isn't possible

In all of these cases nothing is saved, and the thing stays where it was.

### There isn't enough

**What you try:** you borrow 5 cables from Box A-01, which has 3.

**What you see:** “There are only 3 of “Ethernet cable Cat6, 2 m” at Equipment room, Cabinet A, Box A-01, so you can't take 5.”

**What to do:** take 3, and get the rest from another place. The page of the cable lists them all. If there really are 5 in the box, [check the box](scanning.md#check-what-is-really-there) first, so that the number is right.

### Somebody was faster

**What you try:** you open the page of ThinkPad T14 #1 and select **Take**. In the meantime a colleague took it.

**What you see:** “There is no “ThinkPad T14 #1” in stock to take.”

**What to do:** reload the page. It shows that the laptop is in use. If you are holding it in your hands, the entry is wrong: select **I have it now**.

### It was already returned

**What you try:** you select **Put back**, on a page that has been open for a while.

**What you see:** “This is already back, or with somebody else.”

**What to do:** reload the page to see who returned it, and where it is.

### The form isn't complete

| Message | What is missing |
| --- | --- |
| “Which ones? Tick what you are taking first.” | Nothing is ticked on the page of the box |
| “Choose what it is for.” | A reason |
| “Say in a few words what it is for.” | You chose **Other**. Describe it |
| “Choose who it is for, or type a name.” | The person, after you chose **Somebody else** |
| “Choose somebody from the list or type a name, not both.” | Clear one of the two |
| “Say whether it is coming back.” | The answer decides whether it stays in the catalogue |
| “This date is in the past.” | A date from today on, or none |

### It belongs to a person

**What you see:** ““ThinkPad T14 #3” belongs to Tom Becker, so only they or an inventory manager can do this.”

**What to do:** ask Tom. Personal things are in the inventory so that everybody knows whose they are, not so that everybody can use them. See [My items](my-items.md#things-of-your-own).

## If you can't return it

If it is lost or broken, tell the person who looks after the inventory. A manager can [close the entry](../inventory/who-has-what.md#something-is-lost-or-broken). It then leaves your list, and the history keeps what happened.
