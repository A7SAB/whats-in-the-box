# Manage locations

[Wiki](../README.md) › Manage the inventory

This page has the steps to add, rename, move and remove places. If you are setting up a room for the first time, read [How locations work](../concepts/locations.md) first. It explains the three levels, and helps you decide how to name things.

**You need** the permission “Manage locations”. All roles have it, except View Only. Open **Manage**, or **Administration** if you are a manager or administrator, and then **Locations**.

![The list of locations, with the equipment room, its cabinets and boxes](../../docs/images/manual-locations.png)

- **1** Add one place, or many at once.
- **2** Open a place, to see and move the items in it.
- **3** The number of a place. It is on its label and never changes.
- **4** Tick everything inside this one.
- **5** Change the name of this place, or move, archive or delete only this one.
- **6** What you can do with everything that is ticked.

Each place is indented under what it is in. The number of items counts what is inside too.

## Add places

![The page Add places, for four boxes in Cabinet A](../../docs/images/manual-location-form.png)

1. Select **Add places**, or **Add to …** under a room.
2. Say what you are adding (**1**): a room, a cabinet, a shelf, a box or a drawer.
3. Choose where it goes (**2**). For a room you don't see this. **A new room** makes the room at the same time.
4. Say how many (**3**), up to 60.
5. For one place, you can type a name, such as `Box A-04`. If you leave it empty, the place gets its number as its name. Several places at once are always named after their numbers, such as “Box 13” and “Box 14”.
6. Read the gray box (**4**). It says what you will get, and where.
7. Select **Add**.

**Work from large to small:** first the room, then its cabinets, and then what is in them.

The list says what was added. Select **Print labels** beside it to print the labels of the new places, or **Undo** if it was a mistake.

## Do something with several places

1. Tick the places. Hold Shift to take everything between two ticks along, or select **Tick the 3 inside** beside a cabinet.
2. Select **Move**, **Print labels**, **Archive** or **Delete** at the bottom. These buttons appear when something is ticked.
3. Answer the question, and confirm.

Adding, moving, renaming and archiving can be taken back with **Undo**, beside the message that says what was done. It works for ten minutes, as long as that message is on your screen. Deleting can't be undone.

## Rename a place

1. Select **Edit** beside the place.
2. Change the name, and select **Save**.

If you rename a room or a cabinet, everything in it follows. The labels keep working. The text on them is old until you print them again.

## Move a box to another cabinet

You carry Box A-03, with everything in it, to Cabinet B.

1. Tick Box A-03, and any other box that you move with it.
2. Select **Move**.
3. Choose Cabinet B, and select **Move**.

**What changed:** only the box. The number, the label and the contents stay the same, and everything that is in it is now in Cabinet B.

You may want to rename it afterwards, because “Box A-03” in Cabinet B looks strange.

A cabinet or shelf takes everything in it along. If there are other places in it, it can only go straight into a room, because there are [three levels](../concepts/locations.md#three-levels). A room can't move.

## Move the items in a place

1. Select the name of the place.
2. Tick the items. This needs the permission “Change quantities and move stock”.
3. Select **Move**. For things that are counted, change the number if only some of them move.
4. Choose where they go, and select **Move**.

## Archive or delete a place

| | When | What happens |
| --- | --- | --- |
| **Archive** | You no longer use the box | It leaves the lists, and nothing can go in or out. You can restore it |
| **Delete** | You added it by mistake | It is gone, and its label stops working |

- **If there are items in it,** the application asks where they should go, and moves them first.
- **If there are other places in it,** you choose: archive or delete those too, or move them somewhere else first. What is archived inside a place is deleted together with it, and the question names it.

Archived places are at the bottom of the list, under **Archived**. **Restore** also brings back the room and the cabinet that a place is in.

## When it isn't possible

In all of these cases nothing changes.

### The box is in the records

**What you try:** you delete a box that something was borrowed from, or that was the last place of something that is used up.

**What you see:** the name of the box, and “can't be deleted, because the records of items still need it.”

**What to do:** select **Archive instead**. The records of the items still point at this box, and deleting it would damage the history.

### Other messages

| Message | Cause | What to do |
| --- | --- | --- |
| “Choose a place first.” | You didn't say where it goes, or that place was archived in the meantime | Choose one from the list |
| “There is already a “Box A-03” in Equipment room, Cabinet B. Use another name, or rename that one first.” | Two places in the same cabinet can't have the same name | Rename one of them. If the message says that it is archived, you can also restore it |
| “There is already a room called “Equipment room”.” | You chose **A new room** with a name that exists | Choose the room from the list |
| “There are other places in Cabinet A, so that can only go straight into a room.” | It would make a fourth level | Choose a room, or move its boxes first |
| “Leave the name empty to add several. Each gets its number as its name.” | You typed a name for more than one place | Remove the name, or add one at a time |
| “Add between 1 and 60 at a time.” | More than 60 at once, or no number | Add them in several rounds |
| “Somebody changed this meanwhile, so it can't be undone any more.” | A place was changed, or its items were, after what you want to undo | Correct it by hand |
| “This can't be undone any more.” | More than ten minutes passed, or you did something else with places after it | Correct it by hand |
