# Tutorial: set up an equipment room

[Wiki](../README.md) › Get started

You start with an empty inventory and end with a small equipment room that works: two cabinets, labelled boxes, a firewall that is followed by its serial number, and network cables that are counted. It takes about half an hour. When you have done it once with this example, you can do it with your own rooms.

**You need:**

- a running installation. If there is none yet, [install the server](../server/install.md) first
- an Administrator account. A Standard User can do everything here except step 1, and finds the pages under **Manage** where this tutorial says **Administration**
- a printer, for step 4

This is what you are going to build:

```mermaid
flowchart TD
  R["Equipment room"] --> A["Cabinet A"]
  R --> B["Cabinet B"]
  A --> A1["Box A-01"]
  A --> A2["Box A-02"]
  A --> A3["Box A-03"]
  B --> B1["Box B-01"]
  A2 -.- F["FortiGate 60F #1<br/>one piece, with a serial number"]
  A2 -.- C["20 Ethernet cables<br/>counted"]
```

## Step 1: Set the address

Every label that you print contains the address of your inventory. If that address is wrong, all labels are wrong. So this comes first.

1. Open **Administration**, then **Settings**.
2. Look at **Address of this site**. It should be a name that your phones can find, such as `inventory.example.com`, and not a number such as `192.168.1.20`.
3. Change it if needed, and select **Save settings**. [Address and certificate](../server/address-and-certificate.md) explains how to make the name work on your network.

## Step 2: Create the places

You work from large to small: first the room, then the cabinet, then the boxes.

**The room**

1. Open **Administration**, then **Locations**, and select **Add location**.
2. Leave **What is it** on **Room or other place**.
3. Type `Equipment room` under **Room**, and leave the other two fields empty.
4. Select **Save location**.

**The cabinet**

1. Select **Add location** again.
2. Choose **Cabinet** under **What is it**.
3. Type `Equipment room` under **Room**. The field suggests rooms that you already have. Use the suggestion, so that you don't create a second room by a typing mistake.
4. Type `Cabinet A` under **Its own name**, and save.

Do the same for `Cabinet B`.

**The boxes**

1. Select **Add location** and choose **Box**.
2. Type `Equipment room` under **Room**, and `Cabinet A` under **Inside which cabinet, rack or shelf**.
3. Type `Box A-01` under **Its own name**, and save.
4. Repeat this for `Box A-02`, `Box A-03`, and for `Box B-01` in Cabinet B.

The list of locations now looks like this. Every place got a number of its own (**3**).

![The Locations page with the equipment room, its two cabinets and their boxes. Each place has a number](../../docs/images/manual-locations.png)

> [!NOTE]
> Do the names of the boxes not matter to you? Then select **Add numbered places** (**1**). It creates up to 60 boxes at once, named after their numbers.

## Step 3: Decide what to follow, and what to count

Open **Categories and templates**. A new installation has six. A category decides one important thing: does the inventory follow every single item, or does it only count them?

- **Firewalls** are followed **piece by piece**. You want to know where firewall #1 is, and who has it. This category exists already.
- **Cables** are **only counted**. Nobody asks where cable number 14 is. Create this category:

1. Select **Add category**.
2. Type `Cables` under **Name**.
3. Leave **How things are followed** on **Only counted, such as cables and pens**.
4. Choose a colour and an icon, and select **Save category**.

If you are unsure about something, ask yourself: do people bring it back? Then follow it piece by piece. A single model can be an exception later, so you can't go wrong here. [Pieces, counted stock and labels](../concepts/pieces-and-counts.md) has more examples.

## Step 4: Print the labels

1. Go back to **Locations** and tick the four boxes.
2. Select **Labels for ticked** at the bottom.
3. The page shows a real preview on A4. The standard size suits a box, so you can leave it.
4. Read the first sentence on the page. It shows the address that is inside the codes. It must be the one from step 1.
5. Select **Open to print**. In the print window, choose **A4** and **100%**, or **Actual size**.
6. **Scan one label with your phone before you print hundreds.** You should see an empty box: “Nothing is recorded in here.”
7. Cut the labels and stick them on the boxes.

## Step 5: Add the firewall

1. Select **Catalogue** at the top, then **Add item**.
2. Choose **Firewalls**.
3. Type `FortiGate 60F` under **What are you adding?**, and select it below, under **Not in your list yet**.
4. Under **Where, and how many**, choose `Equipment room, Cabinet A, Box A-02` and type `1`.
5. Open **More options**, and type the serial number, such as `FGT60F-EXAMPLE-01`, under **Serial numbers**.
6. Select **Add FortiGate 60F**.

You arrive on the page of **FortiGate 60F #1**. The inventory gave it the number 1, because it is the first piece of this model.

If you like, select **Edit**, open **Brand, numbers and more**, and type `Fortinet` under **Brand** and `FG-60F` under **Model number**. You type this only once, however many of them you will ever have.

## Step 6: Add the cables

1. Select **Add item** and choose **Cables**.
2. Type `Ethernet cable Cat6, 2 m`, and select it below.
3. Under **Where, and how many**, choose Box A-02 and type `20`.
4. You also have 3 in Box A-01. Select **Another location**, choose that box, and type `3`.
5. Open **More options**, and type `10` under **Warn when this many are left**. The dashboard will then tell you when it is time to order.
6. Select the button **Add Ethernet cable Cat6, 2 m**.

The page of the cable shows 23 pcs in total, and how many are in each box. There is no number behind the name, because nobody follows a single cable.

## Step 7: Try it

1. Scan the label of Box A-02 with your phone. You see both the firewall and the 20 cables.
2. Select **Take** and take two cables. The page says “Took 2 × Ethernet cable Cat6, 2 m. 18 left here.”
3. Select **Undo what I just took**. The box has 20 cables again.

Your equipment room works.

## Before other people start

- Give everybody [an account of their own](../administration/users-and-roles.md#add-a-user). The history is only useful when every person has one.
- Make sure that [backups go to another disk](../administration/backups.md#before-you-need-one), and [secure the server](../server/security.md).
- Do some things come in colors or sizes, or would nobody ever count them? [Add a detail](../inventory/adding-items.md#some-are-longer-than-others) to them.
- Do you have a long list in Excel? [Import it](../inventory/import-and-export.md) instead of typing.

> [!NOTE]
> Start with one room and make it correct. An inventory that is right about one room is trusted. One that is half right about ten rooms isn't.

**Next:** [How the inventory is organised](../concepts/how-it-fits-together.md) explains what you just built.
