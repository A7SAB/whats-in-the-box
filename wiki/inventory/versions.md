# Colors, sizes and other versions

[Wiki](../README.md) › Manage the inventory

Shirts come in sizes, filament in colors, and cables in lengths. This page shows how to keep all of them under one name, with a count for each. It also shows what to do if you already have an item for every color.

In this manual, such a kind is called a [version](../concepts/versions-and-conditions.md): the 2m cable is a version of the USB cable. On the screen, you see only what is different, such as **Length 2m**.

**You need** “Edit item details, photos and files”. To add stock, you also need “Add items”, and to combine items, “Archive and delete items”. All roles have these, except View Only.

## Say what is different

**While you add some:** select **Add a detail**, such as Length. [Add items](adding-items.md#some-are-longer-than-others) shows this step by step. This is the usual way.

**For what you have already:**

1. Open the item, and select **Edit**.
2. Under **Details**, select **Add a detail**, and type its name, such as `Length`.
3. If all that you have is the same, type it under **For the ones you have already**.
4. Select **Save**.
5. If you left it empty, the page opens again, with a field for the length beside everything that you have. Fill in what you know.

There can be as many details as you like. Each combination, such as *2m, Black*, has a count of its own.

## Receive more of a version

On the page of the item, select **Add more** beside the right one, not the one at the top. Its details are then already chosen. For a new one, such as 5m, select **Add more** at the top, and **Another** under the length.

## List one that you don't have yet

You want to order a green one, and be warned about it. On the page of the item, select **List one that you don't have yet**, fill in what is different, and select **Add it to the list**. It has a count of 0 until something arrives.

## Another number for one version

You use much more black than white. So you want to order black earlier:

1. On the page of the item, select **Edit** beside the black one.
2. Type the number for it under **Warn at or below**, such as `3`. If you leave it empty, the number for all applies.
3. Under **Low alert**, you can also choose **Off**, for a color that you won't buy again.
4. Select **Save**.

> [!WARNING]
> This number works only if the settings of the item say **What to count: Each version**. That is so for everything that you add a detail to. With **Everything together**, it does nothing, and the page doesn't say so.

## Correct a detail

Select **Edit** beside it, and change the answer, such as from “Grey” to “Gray”. Everything of this kind changes, and its history comes along.

If only some of them were wrong, open [**Edit** at the top of the page](changing-and-removing.md#change-everything-on-one-page). There, each line has fields of its own.

**If you see “There is one with these details already.”**, change it on the page **Edit** at the top instead. Both lines can be “Gray” there. They are then counted together, and each keeps its own page and label.

## Remove a version

Select **Edit** beside it, and then **Delete this**. This works only if no record of it is left.

**What you see otherwise:** “There are still 2 records of this, so it can't be deleted.” The button isn't there then.

**Why:** a record keeps the history of what was there, even if its amount is 0.

**What to do:** if you never want to see the color again, open each of its records and [delete it](changing-and-removing.md#archive-or-delete). If you only ran out, leave it. It costs nothing, and the next delivery finds its place.

> [!WARNING]
> If you delete the last record of a counted item, everything about it goes: its settings, and all of its versions.

## Combine models into one

Somebody added each length by itself: “Ethernet cable Cat6, 2 m” and “Ethernet cable Cat6, 5 m”. You can make them one model with two versions.

```mermaid
flowchart TD
  A["Model<br/><b>Ethernet cable Cat6, 2 m</b><br/>35 pcs in 3 boxes"] --> N["Model<br/><b>Ethernet cable Cat6</b>"]
  B["Model<br/><b>Ethernet cable Cat6, 5 m</b><br/>8 pcs in 1 box"] --> N
  N --> V1["Version <b>2 m</b><br/>35 pcs in the same 3 boxes"]
  N --> V2["Version <b>5 m</b><br/>8 pcs in the same box"]
```

1. Open the model that has the best description and photo. **It stays**, and the others are added to it.
2. At the end of its details, select **Combine with similar items**.
3. Under **Name of all of them**, type a name that fits all of them: `Ethernet cable Cat6`.
4. Under **What is different?**, type `Length`.
5. Tick the models that belong together. Similar names are already in the list. **Show more** has the others in this category.
6. Beside each, check the answer. The application takes what is different in the names, here `2` and `5`. Correct that to `2 m` and `5 m`.
7. Select **Combine what is ticked**.

![The page Combine similar items, with two lengths of the same cable](../../docs/images/manual-combine.png)

**What you see:** “Combined under “Ethernet cable Cat6”. Printed labels keep working.”

**What changed:** there is one model with two versions. Each has the same amounts, places and history as before.

> [!WARNING]
> The description, brand and photo of the other models are dropped, and there is no single step back. Copy anything that you still need first.

| Message | Cause | What to do |
| --- | --- | --- |
| “Choose at least two items.” | Only the first is ticked | Tick another one |
| “Say what is different between them, such as Color.” | The field is empty | Type it, or choose an attribute from the list |
| “Give each of them a different value.” | Two have the same answer | Correct one. If they really are the same, give their stock to one of them, and delete the other |

## When the detail isn't known

What you had before you added a detail says, for example, “Length not known”. That is no problem: it can be counted, moved and taken. To fill it in, select **Edit** on the page of the item.

When you add more, you see “Say the length.” if you leave out a detail that is always asked. To let people skip it, select **Edit**, and clear **Length: always ask**.

## Related subjects

- [Versions, attributes and condition labels](../concepts/versions-and-conditions.md) explains when to use a version, and when a model.
- [What needs attention](needs-attention.md) shows which versions run low.
