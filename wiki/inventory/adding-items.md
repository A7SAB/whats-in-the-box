# Add items

[Wiki](../README.md) › Manage the inventory

A delivery has arrived. This page shows how to record it: something new, more of what you already have, things that come in different lengths or colors, and a whole box of things with serial numbers.

**You need** the permission “Add items”. All roles have it, except View Only.

## Add something

Omar unpacks five USB cables. There were none before.

1. On the dashboard or in the catalogue, select **Add item**.
2. Choose the category, **Cables**.
3. Under **What are you adding?**, type `USB A cable`. While you type, the list below gets shorter. It has two parts:
    - **In your list already.** If it is there, select it. You then add more of it, and it can't end up in the list twice.
    - **Not in your list yet.** Ready-made names, and the one that you typed. Omar selects **USB A cable**.
4. Under **Where, and how many**, choose Box A-02 and type `5`.
5. Select **Add USB A cable**.

![The first page of Add item: the categories, a field for the name, what is in the list already, and what isn't yet](../../docs/images/manual-add-item.png)

**What you see:** “Added 5 × USB A cable.”

The category, the name, the place and the quantity are all that is needed. If you forget one, the page says which, and keeps what you typed. Everything else can wait, unless the category asks for it.

To list something before you have any, type `0` as the quantity.

## Some are longer than others

A week later, three more USB cables arrive. They are 2 m long, and the first five are 1 m.

1. Omar selects **Add item**, **Cables**, and then **USB A cable** under **In your list already**.
2. He selects **Add a detail**.
3. Under **Detail**, he types `Length`, and under **Of the ones you are adding** `2m`.
4. Under **The 5 you have already**, he types `1m`. He could also leave it empty, and fill it in later.
5. He leaves **Always ask this** ticked, chooses the place, types `3`, and saves.

![The second page of Add item: more of a cable, with buttons for the length, a new detail, the place, the quantity and who owns it](../../docs/images/manual-add-detail.png)

**What you see:** “Added 3 × USB A cable, 2m. You now have 8.”

**What changed:** the USB cable is still one thing in the catalogue, with a line for 1m and a line for 2m, each with its own count. From now on, everybody who adds a USB cable is asked for the length. The lengths that you have are buttons, and **Another** is for a new one.

### As many details as you need

You can add more than one detail: length, color, connector, and so on. Select **Add another detail** for each.

- **Always ask this** is ticked: nobody can add more without filling it in.
- It isn't ticked: the question waits under **More options**, and people can skip it.

You can change this later under [**Edit**](changing-and-removing.md#change-everything-on-one-page).

You can type any text: `12m`, `1.5 mm²` or `L (men)`. The names of details are shared, so a filter finds every cable of 2m. What you type is only offered again for the same item. Making a name that nobody used before needs the permission “Manage categories and groups”. Without it, you can use the ones in the list.

### Something that nobody counts

Some things have [only a label](../concepts/pieces-and-counts.md), such as cable ties. The page then asks only where they are, and **How is it now?** There is no quantity.

### Something with an expiry date

If a thing [keeps batches apart](model-settings.md#coming-back-expiry-dates-and-checks), **Batch** and **Expires on** are under **More options**. Add each delivery by itself, so that the inventory knows which ones expire first.

### What the ready-made names do

Some of the names under **Not in your list yet** are [templates](../administration/templates.md), or come from a [pack](../administration/packs.md). They know what to ask. Templates that suit every category are under **Start from a template**. For example, **Filament** asks for a material and a color. You don't have to choose one: your own name always works, and you can add details to it at any time.

### Choose a good name

| Instead of | Write | Because |
| --- | --- | --- |
| Laptop #3 from the office | ThinkPad T14 | The inventory keeps the number and the place itself |
| USB A cable 2m black | USB A cable, with the details Length and Color | The next one may be 1m, or white |
| Cable | Ethernet cable Cat6 | There will be a second kind of cable |

### All the fields

| Field | What it is for |
| --- | --- |
| **Location**, **Quantity** | Where you put them, and how many. Select **Another location** if you divide them, and **Remove** if you don't need that row after all |
| **Serial numbers** | One on each line. They are at the top if the category requires them, and otherwise under **More options** |
| **Owned by** | The organisation, you, or somebody else. Something personal needs no location: choose **With its owner**. See [Things of your own](../everyday/my-items.md#things-of-your-own) |
| **Condition** | Under **More options**: the state of what you add, such as New or Used. **Another** is for [a word of your own](../concepts/versions-and-conditions.md#condition-labels-how-something-is-now) |
| **Warn when this many are left** | Under **More options**: from this number on, it is [marked as low](quantities-and-moving.md#be-warned-when-something-runs-low). Each length or color is counted by itself |
| **Notes** | Under **More options**: about these, such as “small scratch on the lid” |

Photo, brand, model number, description and unit aren't here. If you need them, select **Edit** on the page of the item, and open **Category, photo, brand and more**. A category can also [require the brand or the model number](../administration/categories.md#what-people-are-asked-for). Then this page asks for them.

## Add more of something you have

- **From its page:** select **Add more**. If there are several lengths or colors, select **Add more** beside the right one. It is then already chosen.
- **From Add item:** choose it under **In your list already**.
- **For counted things**, such as 50 more cables, you can also open the item, type `50` beside the place, and select **Add**.

New pieces, such as a third firewall, get the next number, #3.

## Record serial numbers

A serial number belongs to one piece. You can type it, or use a barcode scanner that types for you.

**While adding.** Put one number on each line. If you use one place and leave the quantity empty, the number of lines decides how many pieces there will be. So you can scan ten devices one after the other and save.

**Later.**

1. Open the model and select **Fill in serial numbers**.
2. Type what you know. The rest can wait.
3. Select **Save serial numbers**.

**What is still missing?** In the catalogue, set the filter **Serial number** to **Missing**.

> [!WARNING]
> Leave the field empty if you don't know the number. With “n/a” or “unknown”, the filter thinks that it is filled in, and nobody will ever look for the real number.

Everybody who is signed in can see and search serial numbers. Somebody without an account can't.

## When the form is refused

Nothing is added until the whole form is right. What you typed stays, except that you have to choose photos again.

### A serial number exists already

**What you try:** you add a firewall with the serial number `fgt60f-example-02`.

**What you see:** “Serial number fgt60f-example-02 is already recorded for “FortiGate 60F #2”.”

**Why:** a serial number identifies one device. Capitals make no difference.

**What to do:** search for the number and open the other piece. Usually it is the same device, and somebody recorded it earlier. Then you don't need to add it. If the other one has the wrong number, correct it there first.

### The numbers don't match

| Message | Cause | What to do |
| --- | --- | --- |
| “You entered 3 serial numbers for 2 pieces.” | More lines than pieces | Correct the quantity, or remove a line |
| “The same serial number is in the list twice.” | You scanned one device twice | Remove one, and scan the missing device |
| ““Firewalls” always needs the serial numbers. Enter one on each line.” | The category requires them, and there is none |
| “Serial number is required in “Firewalls”. Enter one for each piece, each on its own line.” | The category requires them, and some are missing | Enter them all. If you can't, ask for the category to be changed to optional |
| ““Cables” is only counted, so it has no serial numbers.” | Counted things have none | Clear the field |

### Something is missing or impossible

| Message | What to do |
| --- | --- |
| “Choose a category.” | Select one of the pictures |
| “Type what it is, or choose one below.” | Type a name |
| “You have more than one with this name. Choose one below.” | Two things have this name, with another brand or number. Select the right one |
| ““Ethernet cable Cat6” is in your list already, without serial numbers. Give this one another name.” | The name is taken by something that is followed in another way. The message can also be about batches, or about a detail that you may not change. Use another name, or ask somebody who may change the first one |
| “Choose where they are.” | Choose a location |
| “Say how many.” | Type a quantity |
| “Say the length.” | This detail is always asked. Select an answer, or **Another** |
| “Say which detail this is, such as Length.” | You typed an answer without a name. Type the name, or remove the detail |
| ““Length” is there already.” | It is one of the questions above. Answer it there |
| “Your account can't add a new name. Choose one from the list.” | New names need “Manage categories and groups”. Choose one that exists, or ask for it |
| “Ensure this value is greater than or equal to 0.” | A quantity can't be negative |
| “You can add up to 200 pieces at a time.” | Add them in two rounds, or [import a list](import-and-export.md) |

## Many things at once

- **A list in Excel:** [import it](import-and-export.md), up to 20,000 rows.
- **A product line that you use often:** make a [pack](../administration/packs.md) with all models, and tick what you need.
- **Two hundred of the same:** think again whether you want to follow [each one](../concepts/pieces-and-counts.md). Counting may be enough.
