# Packs and logos

[Wiki](../README.md) › Administration

A pack is a ready-made list for a kind of place. Instead of thinking up twenty categories for an electronics lab, you tick the ones you need. A pack can hold categories, items (models) with their colors or sizes, templates, groups, locations and logos.

**You need** “Manage categories and groups”. To add models, locations or templates from a pack, you also need the permission for those.

## Use a ready-made pack

Eight come with the application: IT in an office, university or school lab, electronics lab and makerspace, workshop and maintenance, small office or school, sound and video, clinic and first aid, and kitchen and café.

![The Packs page with the packs that come with the application](../../docs/images/packs.png)

1. Open **Administration** or **Manage**, and then **Packs**. Choose one.
2. Look through the list, and clear what you don't need. What you already have is marked.
3. Select **Add what is ticked**.

**Adding a pack only adds.** It never changes or removes what you have. If a category has the same name, yours stays. Nothing comes with a quantity: the models start at 0.

**Where are the new models?** You find them when you select **Add item** and choose the category. The catalogue hides what nothing was ever added to. Select the link that says, for example, “30 never added” to see them.

## Type a list of your own

You buy everything of one kind from the same manufacturer, and want all of it ready to choose. You don't need a file for that:

1. On the page **Packs**, select **Type a list**.
2. Fill in the **Manufacturer** and the **Category**. A category that doesn't exist yet is made when you add something from the list.
3. Under **Items**, write one on each line. A model number goes after a comma: `Label printer, LP-200`. You can also paste two columns from a spreadsheet.
4. Choose a [**template**](templates.md) if all of them work the same way. Each item gets its settings: what to ask, how to count it and when to warn.
5. Select **Save and choose**. Tick what you want, and select **Add what is ticked**.

The list is a pack with the name of the manufacturer, unless you give it another name. If you type a list with the same name later, the new lines are added to it, and those that are there already are left out. To take a line out, remove the pack and type the list again. What you added from it stays.

If a line can't be used, you see its number, such as “Line 1: the name must have 2 to 160 characters.” Nothing is saved, and what you typed is still there.

## See one manufacturer

If packs name manufacturers, the pages have **By manufacturer** at the top. Select one, and you see only the packs, and in a pack only the items and templates, from that manufacturer. What you add brings its category along. The packs that come with the application name none.

## Add a pack from somebody else

Choose the file under **Add a pack file**, and select **Add pack**. A pack without logos is a `.json` file, and one with logos is a `.zip`.

If you add a newer version of a pack, it replaces the older one in your list. The page then offers only what you don't have yet. If a model that you have comes in new sizes, you see **Add the new versions**. This isn't ticked, because not everybody wants every size. The settings of your model stay as they are.

Beside some models, you see “You have one like this, with other details”. Perhaps you added “AA battery” before, and the pack has “Battery” with the version “AA”. Look at yours first. To have both as one, [combine them](../inventory/versions.md#combine-models-into-one).

### The pack isn't accepted

**What you see:** “The pack wasn't added. 1 thing to correct:”, and a list with the place of each problem, such as “This is not valid JSON. Line 1, character 2”.

**What changed:** nothing. A pack is checked completely before anything is stored.

**What to do:** correct the file, or ask the person who made it. The page also has **Let an assistant correct it**. This copies a text with the problems, which you can paste into Claude or another assistant together with your file. The application itself sends nothing.

[Pack format](../reference/pack-format.md) describes every part of the file.

## Add logos

Choose pictures under **Add logos**. They must be PNG, JPEG or WebP. SVG isn't accepted, because such a file can contain a program.

Then open a category, and choose the logo there.

## Share your own lists

Do you have a second branch, or colleagues elsewhere with the same equipment?

1. Under **Make a pack of your own lists**, tick what goes in: items, templates, groups, locations. Categories are always in it. Under **From which manufacturer?**, you can choose one. Then only its items and templates are in the pack, with the categories that they need.
2. Select **Download the pack**.

Quantities, serial numbers, people and notes are never in it. Models take their settings and versions along. The new pack can be read by version 1.7 of the application and later, but not by older ones.

> [!WARNING]
> The names of your rooms and models are in it, if you ticked them. Read through the file before you publish it. “Safe behind the painting” isn't something to share.

## Remove a pack

Open the pack, and select **Remove this pack**. Everything that you added from it stays. Categories that use one of its logos go back to their icon.
