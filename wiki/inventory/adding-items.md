# Add items

[Wiki](../README.md) › Manage the inventory

A delivery has arrived. This page shows how to record it: something new, something with colors or sizes, more of what you already have, and a whole box of things with serial numbers.

**You need** the permission “Add items”. All roles have it, except View Only.

## First: does the model exist already?

Search for it. This takes five seconds, and avoids the most common mess in an inventory: the same thing under two names.

```mermaid
flowchart TD
  A["Something arrived"] --> B{"Does the search<br/>find the model?"}
  B -- "No" --> N["Add something new"]
  B -- "Yes" --> C{"How is it followed?"}
  C -- "Only counted" --> D["Open it, and Add the number<br/>beside its place"]
  C -- "Piece by piece, or<br/>with versions" --> E["Open the model,<br/>and select Add more"]
  C -- "Only a label" --> F["Open it, and select<br/>how it is now"]
```

## Add something new

Omar unpacks two FortiGate 60F firewalls. There were none before.

1. On the dashboard or in the catalogue, select **Add item**.
2. Choose the category, **Firewalls**.
3. Under **Model**, leave **+ New model**, and type the name: `FortiGate 60F`.
4. Under **Where, and how many**, choose Box A-02 and type `2`.
5. Select **Add item**. To continue with the next thing, select **Add, then add more** instead.

![The form Add item, with the category, the name, more details, the place and the buttons](../../docs/images/manual-add-item.png)

- **1** The category you need isn't there? Add it here, if your account may.
- **2** A [template](#start-from-a-template) that fills in the settings. You don't need one for a firewall.
- **3** The name, as people say it and search for it.
- **4** Brand, model number, part number, description, and the warning when it runs low.
- **5** The place and the quantity. Select **Another location** if you divide them.
- **6** Saves, and keeps the form open for the next thing.

**What you see:** “Added 2 × FortiGate 60F.”

**What changed:** there is one new model, with two pieces, #1 and #2. Each is in Box A-02 and has a page of its own.

Only the category and the name are always needed. Everything else can be added later, unless the category or a template requires it. Without a place and a quantity, you see “None are in stock yet.”, and the catalogue hides the model until the first one arrives.

## Start from a template

For a firewall, a name is enough. Other things need more: a color, an expiry date, or an answer to “Is it opened?”. A template knows what to ask. The list **Start from a template** shows those of your category first, and then those for anything:

| Template | Choose it for |
| --- | --- |
| **Chemical** | Things with a batch and an expiry date |
| **Clothing** | Things in sizes |
| **Consumable** | Things that nobody counts, such as cable ties |
| **Device** | Devices with a warranty, each with its own serial number |
| **Filament** | Things in colors, that can be opened or unopened |
| **Tool** | Tools that come back, without asking which one it was |

Your organisation may have [others](../administration/templates.md). A template only fills in the form. You can change what it filled in, unless it is locked, and choosing another one takes back what the first one filled in.

### Something with colors or sizes

Omar unpacks two blue spools of a new kind of filament.

1. He selects **Add item**, and the category **3D printing**.
2. Under **Start from a template**, he chooses **Filament**. The form now asks for a material, a diameter and a color.
3. He types the name `PETG filament`, without the color, because green may come next month.
4. Under **Material**, he types `PETG`. Under **Color**, he chooses **Blue**. Below it, the form says “Each one gets its own count.”
5. He chooses the place, types `2`, and leaves **Condition** on **Unused**.
6. He selects **Add item**.

![The form Add item with the template Filament: it asks for a material, a diameter, a color and a condition](../../docs/images/manual-add-from-template.png)

**What you see:** “Added 2 × PETG filament, Blue.”

**What changed:** there is one new model, with one [version](../concepts/versions-and-conditions.md), Blue. The next color is another version of it, not another model.

### Something that nobody counts

With the template **Consumable**, there is no quantity. The form asks only where it is, and **How is it now?**

### Something with an expiry date

With the template **Chemical**, the form also asks for a **Batch**, such as the number on the box, and **Expires on**. Add each delivery by itself, so that the inventory knows which tubes expire first.

### Without a fitting template

Open **More settings** at the end of the form. It has the same choices as the page [Settings of a model](model-settings.md). If your choices need new answers, you see “Nothing is added yet. There are other questions now, so check them and add it again.” That isn't an error. Fill in the new fields, and select **Add item** again.

Special settings also become a template, so that the next one is quicker. If this is really a single case, tick **Don't make a template**.

### Choose a good name

| Instead of | Write | Because |
| --- | --- | --- |
| Laptop #3 from the office | ThinkPad T14 | The inventory keeps the number and the place itself |
| FG-60F Fortinet | FortiGate 60F, with the brand and model number in their own fields | The search looks in those fields too |
| Cable | Ethernet cable Cat6, 2 m | There will be a second kind of cable |

### All the fields

| Field | What it is for |
| --- | --- |
| **Photo** | A photo of the model. You need it only once, for all pieces |
| **Brand**, **Model number**, **Part number**, **Description** | The same for all pieces of the model |
| **Unit** | What you count: pcs, box, pack, metre |
| **Warn when the total is at or below** | From this number on, the model is [marked as low](quantities-and-moving.md#be-warned-when-something-runs-low). With versions, the number is for each version |
| **Condition**, **How is it now?** | The state of what you add, if the model has [condition labels](../concepts/versions-and-conditions.md#condition-labels-how-something-is-now) |
| **Batch**, **Expires on** | If the model keeps batches apart |
| **Usual location** | Is suggested the next time somebody adds more |
| **Serial numbers** | One on each line |
| **Groups** | Tick all that fit, or type a new name |
| **Owned by** | The organisation, you, or somebody else. See [Things of your own](../everyday/my-items.md#things-of-your-own) |
| **Notes** | About this piece, such as “small scratch on the lid” |

## Add more of something you have

**For pieces**, such as a third firewall:

1. Open the model, and select **Add more**.
2. Choose the place, and type how many.
3. Select **Add item**. The new piece gets the next number, #3.

**For something with versions**, such as filament, open the model, and select **Add more** beside the color. If the color is new, select **Add more** at the top, and choose **+ New version**.

**For counted things**, such as 50 more cables, open the item. Type `50` beside the place where you put them, and select **Add**. If you use **Add item** with the same name and category anyway, the application recognises it and raises the number, instead of making a second line.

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
| “Serial number is required in “Firewalls”. Enter one for each piece, each on its own line.” | The category requires them | Enter them all. If you can't, ask for the category to be changed to optional |
| ““Cables” is only counted, so it has no serial numbers.” | Counted things have none | Clear the field |

### Something is missing or impossible

| Message | What to do |
| --- | --- |
| “Give it a name.” | Type a name for the new model, or choose an existing one |
| “Choose a category.” | Select one of the pictures |
| “Material is required.” | The template asks for it. Fill it in, or open **More settings** and clear **Must be filled in** for this model |
| “Choose which version this is.” | The model has versions. Choose one, or **+ New version** |
| “Choose or type: Color.” | You chose **+ New version**. Say which color it is |
| “This field is required.”, below the location | You typed a quantity without a place |
| “Ensure this value is greater than or equal to 0.” | A quantity can't be negative |
| “You can add up to 200 pieces at a time.” | Add them in two rounds, or [import a list](import-and-export.md) |

## Many things at once

- **A list in Excel:** [import it](import-and-export.md), up to 20,000 rows.
- **A product line that you use often:** make a [pack](../administration/packs.md) with all models, and tick what you need.
- **Two hundred of the same:** think again whether you want to follow [each one](../concepts/pieces-and-counts.md). Counting may be enough.
