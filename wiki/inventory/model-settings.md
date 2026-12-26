# Settings of a model

[Wiki](../README.md) › Manage the inventory

Most things never need this page: a name, a place and a quantity are enough, and [details](adding-items.md#as-many-details-as-you-need) such as a length can be added at any time.

Each model can have its own way to be followed, its own low alert, and its own attributes and condition labels. This page goes through all of them, from the one that you need most to the ones that you may never open. [Versions, attributes and condition labels](../concepts/versions-and-conditions.md) explains the ideas behind them.

**You need** “Edit item details, photos and files”. All roles have it, except View Only.

## Open the settings

1. Open the item or its model.
2. At the end of the details, select **Settings**.
3. Change what you need, and select **Save settings**.

The same settings are in every [template](../administration/templates.md).

![The page Settings of PLA filament, with how to keep track, the low alert, the attributes, and two parts that are closed](../../docs/images/manual-model-settings.png)

- **1** How to keep track.
- **2** The number at which you want to be told, and what is counted for it.
- **3** Details, condition labels, and the less usual settings. Select a line to open or close it.
- **4** Saves the settings.
- **5** Saves them, and keeps a copy for the next model like this. See [Templates](../administration/templates.md).

## How do you want to keep track?

| Choice | Use it for | When somebody takes one |
| --- | --- | --- |
| **The same way as its category** | Almost everything | As the category says |
| **Only a label, such as exists, running low or none** | Cable ties, cleaning wipes, screws in a jar | They say how it is now |
| **A count, such as cables and pens** | Things that you order by number | The number goes down |
| **Each piece, such as switches and laptops** | Things that people bring back | It asks who and what for |

So a category can hold both. “Tools” may be counted, and the one expensive drill in it is followed piece by piece. [Pieces, counted stock and labels](../concepts/pieces-and-counts.md) helps you to choose.

## Say when it runs low

**Say when it runs low** is ticked. Under **When this many are left, or fewer**, type the number at which you want to order more. Leave it empty for no warning. Then choose **What to count**:

| Choice | The inventory compares the number with | Example |
| --- | --- | --- |
| **Everything together** | All of it, in all places | 35 cables in three boxes, alert at 10: no warning |
| **Each version** | Each version by itself | Ten spools, but only one red one, alert at 1: “Red: low” |
| **One place** | What is in one place, and in everything inside it | 3 cables in Box A-01, alert at 5: warning, although Box A-02 has 20 |

For **One place**, choose it under **Which place**. If a cabinet is chosen, its boxes count too.

**Refill or buy?** When one place is low, the inventory looks at the others. Is there more somewhere else? Then it says **Refill**, and from where. If there isn't enough anywhere, it says **Buy**.

One version can have a number of its own: see [Another number for one version](versions.md#another-number-for-one-version). If you never want to be told about this model, clear **Say when it runs low**.

[What needs attention](needs-attention.md) shows where the warnings appear.

## Attributes

On the screen, an attribute is called a **detail**. Open **Details**, and select **Add a detail**.

| Field | What to fill in |
| --- | --- |
| **Name** | The question, such as `Material`. While you type, the attributes that exist already are offered. Use the same one if it fits, so that a filter finds both models |
| **Value** | The answer, if it is the same for all |
| **It is** | **The same for all of them**, **Can differ, each counted apart**, or **Different for each piece or amount** |
| **Kind** | Leave it as it is, or choose Text, Number, Date, List to choose from, Color, or Yes or no |
| **Choices** | For a list or a color: one on each line. They belong to this item only, and what people type later joins them. To show a color with it, write `Navy = blue` |
| **Always ask this** | Nobody can add more without it |
| **Warn this many days before** | For a date that isn't the same as others, such as “Warranty until” |

The arrows change the order, and **Remove** takes the attribute off this model. What people had filled in isn't lost: if you add the same attribute again, it is back.

> [!NOTE]
> To make a **new** attribute, you also need “Manage categories and groups”, because everybody will see it in the list. Without that permission you can use the ones that exist.

## Condition labels

Open **Condition labels**, and select **Add a label**. For each one, write the word, and choose what it means:

| Field | What it does |
| --- | --- |
| **Label** | Your own word, such as `Opened` |
| **It means** | **Fine**, **Running low**, or **We don't have it** |
| **Counts for the low alert** | Clear it for what is there but shouldn't count, such as opened packs |
| **Can't be taken while it has this label** | For broken things |

New things get the first label that means “fine”, so put the usual one at the top.

If a model has only a label and no count, and you write none yourself, it gets three: *Exists*, *Running low* and *None*.

## Coming back, expiry dates and checks

These are for special cases:

| Setting | What it does | Example |
| --- | --- | --- |
| **When somebody takes one** | As usual, pieces come back, and counted things are used up. You can say the opposite | Ten crimping tools: nobody cares which one, but they must come back. Choose **It comes back, such as a hammer** |
| **Keep batches apart, each with its own expiry date** | Asks for a batch and a date with each delivery | Thermal paste, glue, medicine |
| **Warn this many days before a batch expires** | When it appears under **Dates** | `30` |
| **Ask for a check when nobody looked for this many days** | It appears under **Not checked for a long time** | `90` for a first aid kit |

## Example: ten tools that must come back

Omar has three crimping tools. They have no serial numbers, and nobody asks which one it is. But people forget to bring them back, and one is broken.

1. He opens the settings, and chooses **A count, such as cables and pens**.
2. Under **Coming back, expiry dates and checks**, he chooses **It comes back, such as a hammer**.
3. Under **Condition labels**, he writes `Good`, and `To be repaired`. For the second, he ticks **Can't be taken while it has this label**.
4. He saves, opens the item, and marks one as **To be repaired**.

**What changed:** when Sara takes one, she is asked what for, and it is on her list until she returns it. Two can be taken. The third is under **Can't be taken now**, and on the page [Needs attention](needs-attention.md).

The template **Tool** has exactly these settings, so for the next tool he only chooses that.

## When something is locked

If a part is gray, you see: “Locked by the template, so it is the same for everything made with it. Somebody who manages templates can change it.” Your organisation decided this once for all models of this kind. You can still fill in the value of an attribute, and the place of an alert. For everything else, ask the person who [manages the templates](../administration/templates.md).

## When the settings are refused

In all of these cases, nothing is saved.

### An attribute that already makes versions

**What you try:** you remove the attribute “Color” from the filament, or choose **The same for all of them** for it.

**What you see:** ““Color” is filled in already, so it can't be removed. Empty it everywhere first.”

**Why:** each color has its own count. Without the attribute, the inventory wouldn't know what those counts belong to.

**What to do:** if you only want people to be able to skip it, clear **Always ask this**. If you don't need the colors at all, select **Edit** on the page of the item, empty the color on every line, and then remove the attribute.

The other way round always works: if **The same for all of them** turns into **Can differ, each counted apart**, everything that you have keeps the answer that it had.

### Other messages

| Message | Cause | What to do |
| --- | --- | --- |
| ““Color” isn't the same for all of them, so this can't change. Empty it everywhere first.” | You chose **The same for all of them**, but there are several colors | Leave it, or empty it first |
| ““Color” exists already, as “Color”. Use that kind, or choose another name.” | The attribute exists, with another kind. It is shared, so it has one kind everywhere | Choose the kind that the message names at the end, or another name |
| ““length” is in the list twice.” | Capitals make no difference | Remove one |
| “Choose the place that the alert is about.” | **One place** is chosen, but no place | Choose it under **Which place** |
| “At least one condition label must mean that it is fine.” | All labels mean “low” or “none” | Change one, or add one such as `Good` |
| “One label must mean that you don't have it.” | Things without a count need a word for “nothing left” | Add one, such as `None` |
| “This model has numbered pieces, so a label alone isn't enough for it.” | Each piece has a number and perhaps a serial number | Keep **Each piece** |
| “Somebody still has some of these. Record the return first.” | You change how it is followed while some are in use | Record the return, and try again |
| “Your account can't add new attributes. Choose one from the list.” | You need another permission for that | Choose one that exists, or ask somebody who manages categories |

## Related subjects

- [Colors, sizes and other versions](versions.md)
- [Templates](../administration/templates.md), to use the same settings again
- [Limits](../reference/limits.md#models-and-their-settings): how many of each
