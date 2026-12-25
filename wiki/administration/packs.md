# Packs and logos

[Wiki](../README.md) › Administration

A pack is a ready-made list for a kind of place. Instead of thinking up twenty categories for an electronics lab, you tick the ones you need. A pack can hold categories, models, groups, locations and logos.

**You need** “Manage categories and groups”. To add models or locations from a pack, you also need the permission for those.

## Use a ready-made pack

Eight come with the application: IT in an office, university or school lab, electronics lab and makerspace, workshop and maintenance, small office or school, sound and video, clinic and first aid, and kitchen and café.

![The Packs page with the packs that come with the application](../../docs/images/packs.png)

1. Open **Administration** or **Manage**, and then **Packs**. Choose one.
2. Look through the list, and clear what you don't need. What you already have is marked.
3. Select **Add what is ticked**.

**Adding a pack only adds.** It never changes or removes what you have. If a category has the same name, yours stays. Nothing comes with a quantity: the models start at 0.

## Add a pack from somebody else

Choose the file under **Add a pack**, and select **Add pack**. A pack without logos is a `.json` file, and one with logos is a `.zip`.

If you add a newer version of a pack, it replaces the older one in your list. The page then offers only what you don't have yet.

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

1. Under **Make a pack of your own lists**, tick what goes in: models, groups, locations. Categories are always in it.
2. Select **Download the pack**.

Quantities, serial numbers, people and notes are never in it.

> [!WARNING]
> The names of your rooms and models are in it, if you ticked them. Read through the file before you publish it. “Safe behind the painting” isn't something to share.

## Remove a pack

Open the pack, and select **Remove this pack**. Everything that you added from it stays. Categories that use one of its logos go back to their icon.
