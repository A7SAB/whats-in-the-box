# Manage locations

[Wiki](../README.md) › Manage the inventory

This page has the steps to add, rename, move and remove places. If you are setting up a room for the first time, read [How locations work](../concepts/locations.md) first. It explains the three levels, and helps you decide how to name things.

**You need** the permission “Manage locations”. All roles have it, except View Only. Open **Manage**, or **Administration** if you are a manager or administrator, and then **Locations**.

![The list of locations, with the equipment room, its cabinets and boxes](../../docs/images/manual-locations.png)

- **1** Add several boxes, drawers or shelves in one step.
- **2** Add one place.
- **3** The number of a place. It is on its label and never changes.
- **4** Change this place.
- **5** Add something inside this cabinet.
- **6** Print labels for what you ticked.

## Add one place

![The form for a location, with four fields](../../docs/images/manual-location-form.png)

1. Select **Add location**.
2. Say what it is: a room, a cabinet, a shelf, a box or a drawer (**1**).
3. Type the room, or choose one that exists (**2**).
4. If it is inside a cabinet, type or choose that (**3**).
5. Give it its own name (**4**), such as `Box A-04`. If you leave this empty for a box or a drawer, it gets its number as its name.
6. Select **Save location**.

**Work from large to small:** first the room, then its cabinets, and then what is in them.

## Add many boxes at once

1. Select **Add numbered places**.
2. Say how many, and whether they are boxes, drawers or shelves.
3. Say in which room and cabinet they are, and save.

You go straight to their labels. The boxes are called “Box 13”, “Box 14” and so on, after the numbers they got. You can add 60 at a time.

This is the quickest start. Rename a box later if you prefer “Box A-04”. The number stays.

## Rename a place

1. Select **Edit** beside the place.
2. Change the name, and save. You see “Saved” with the new name.

If you rename a room or a cabinet, everything in it follows. The labels keep working. The text on them is old until you print them again.

## Move a box to another cabinet

You carry Box A-03, with everything in it, to Cabinet B.

1. Select **Edit** beside Box A-03.
2. Under **Inside which cabinet, rack or shelf**, choose Cabinet B. Change the room too, if it is in another room.
3. Save.

**What changed:** only the box. The number, the label and the contents stay the same, and everything that is in it is now in Cabinet B.

You may want to rename it afterwards, because “Box A-03” in Cabinet B looks strange.

## Archive or delete a place

| | When | What must be true |
| --- | --- | --- |
| **Archive** | You no longer use the box | It is empty |
| **Delete** | You added it by mistake | Nothing was ever kept in it |

An archived place leaves the lists, and nothing can go in or out. The history of the things that were in it stays correct. You can restore it.

> [!WARNING]
> **Start with the boxes, and end with the cabinet.** The application checks what lies in the cabinet itself, but not whether there are still boxes in it. If you archive Cabinet A first, its boxes stay active and still say “Cabinet A”. The same is true for a room.

## When it isn't possible

In all of these cases nothing changes.

### The box isn't empty

**What you try:** you archive Box A-02, which still has a firewall and cables.

**What you see:** “Equipment room, Cabinet A, Box A-02 still has items in it. Move or archive them first.”

**What to do:** open the box to see what is in it. [Move each item](quantities-and-moving.md#move-something-to-another-place) to another place. Then archive the box. Things that somebody has borrowed from this box don't count as being in it. They need another place when they come back.

### The box was used before

**What you try:** you delete a box that is empty now, but had something in it in the past.

**What you see:** the name of the box, and “is used by items, so it can't be deleted. Move those items first, or archive it instead.”

**What to do:** archive it. The records of the items still point at this box, and deleting it would damage the history.

### Other messages

| Message | Cause | What to do |
| --- | --- | --- |
| “This location already exists.” | There is a place with the same room, cabinet and name. It may be archived | Use that one, restore it, or choose another name |
| “This field is required.” | The room is empty | Each place needs a room |
| “There are boxes, drawers or shelves in this one, so it can't go inside another cabinet.” | It would make a fourth level | Move its boxes first |
| “Ensure this value is less than or equal to 60.” | More than 60 at once | Add them in several rounds |
