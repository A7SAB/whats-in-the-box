# Colors, sizes and other versions

[Wiki](../README.md) › Manage the inventory

Shirts come in sizes, filament in colors, and screws in lengths. This page shows how to keep all of them under one name, with a count for each. It also shows what to do if you already have a model for every color.

**You need** “Edit item details, photos and files”. To add stock, you also need “Add items”, and to combine models, “Archive and delete items”. All roles have these, except View Only.

## Make a model with versions

**With a template, it is ready.** When you [add something new](adding-items.md#something-with-colors-or-sizes), choose **Filament** for colors, or **Clothing** for sizes.

**For something else,** say yourself what makes the versions:

1. Open the model, and select **Settings of this model**.
2. Open **Attributes**, and select **Add an attribute**.
3. Type the name, such as `Length`. Under **It is**, choose **Makes versions, each with its own count**.
4. As the kind, choose **List to choose from**, and type the choices, one on each line.
5. To be told about each version by itself, choose **Each version** under **What to count**.
6. Select **Save settings**.

## Add a version

A color that you didn't have before has arrived. There are two ways:

- **Together with the stock.** On the page of the model, select **Add more**. Under **Version**, choose **+ New version**, say which color it is, how many there are, and where. This is the usual way.
- **Without stock.** Select **Add a version**, and fill in the color. It has a count of 0 until something arrives.

**What you see:** “Added the version “Blue”.” You can type a color that isn't in the list. It is then offered to everybody the next time.

## Receive more of a version

On the page of the model, select **Add more** beside the version, not the one at the top. The version is then already chosen.

## Another number for one version

You use much more black than white. So you want to order black earlier:

1. On the page of the model, select **Edit** beside the version.
2. Under **Warn at or below**, type the number for this version, such as `3`. If you leave it empty, the number of the model applies.
3. Under **Low alert**, you can also choose **Off**, for a color that you won't buy again.
4. Select **Save version**.

> [!WARNING]
> This number works only if the settings of the model say **What to count: Each version**. With **Everything together**, it does nothing, and the page doesn't say so.

## Rename a version

Select **Edit** beside it, and change the answer, such as from “Grey” to “Gray”. All of its records and its history come along.

**If you see “This version exists already.”**, there is one with the new name. You can't join two versions by giving them the same name. Move the stock instead: take it out of one, and add it to the other.

## Remove a version

Select **Edit** beside it, and then **Delete this version**. This works only if no record of it is left.

**What you see otherwise:** “There are still 2 records of this version, so it can't be deleted.” The button isn't there then.

**Why:** a record keeps the history of what was there, even if its amount is 0.

**What to do:** if you never want to see the color again, open each of its records and [delete it](changing-and-removing.md#archive-or-delete). If you only ran out, leave it. It costs nothing, and the next delivery finds its place.

> [!WARNING]
> If you delete the last record of a counted model, the whole model goes, with its settings and all of its versions.

## Combine models into one

Before you had versions, somebody added a model for each length: “Ethernet cable Cat6, 2 m” and “Ethernet cable Cat6, 5 m”. You can make them one model with two versions.

```mermaid
flowchart TD
  A["Model<br/><b>Ethernet cable Cat6, 2 m</b><br/>35 pcs in 3 boxes"] --> N["Model<br/><b>Ethernet cable Cat6</b>"]
  B["Model<br/><b>Ethernet cable Cat6, 5 m</b><br/>8 pcs in 1 box"] --> N
  N --> V1["Version <b>2 m</b><br/>35 pcs in the same 3 boxes"]
  N --> V2["Version <b>5 m</b><br/>8 pcs in the same box"]
```

1. Open the model that has the best description and photo. **It stays**, and the others are added to it.
2. At the end of its details, select **Combine similar models**.
3. Under **Name of the model**, type a name that fits all of them: `Ethernet cable Cat6`.
4. Under **What is different?**, type `Length`.
5. Tick the models that belong together. Similar names are already in the list. **Show more** has the others in this category.
6. Beside each, check the answer. The application takes what is different in the names, here `2` and `5`. Correct that to `2 m` and `5 m`.
7. Select **Combine what is ticked**.

![The page Combine similar models, with two lengths of the same cable](../../docs/images/manual-combine.png)

**What you see:** “Combined under “Ethernet cable Cat6”. Printed labels keep working.”

**What changed:** there is one model with two versions. Each has the same amounts, places and history as before.

> [!WARNING]
> The description, brand and photo of the other models are dropped, and there is no single step back. Copy anything that you still need first.

| Message | Cause | What to do |
| --- | --- | --- |
| “Choose at least two models.” | Only the first is ticked | Tick another one |
| “Say what is different between them, such as Color.” | The field is empty | Type it, or choose an attribute from the list |
| “Give each of them a different value.” | Two have the same answer | Correct one. If they really are the same, give their stock to one of them, and delete the other |

## When you take or add without a version

| Message | Where | What to do |
| --- | --- | --- |
| “Choose which version this is.” | You add more to a model with versions | Choose one, or **+ New version** |
| “Choose or type: Color.” | You chose **+ New version**, and left the color empty | Fill it in |

A record that was there before the model had versions doesn't have one yet. Open it, select **Edit**, and choose the version.

## Related subjects

- [Versions, attributes and condition labels](../concepts/versions-and-conditions.md) explains when to use a version, and when a model.
- [What needs attention](needs-attention.md) shows which versions run low.
