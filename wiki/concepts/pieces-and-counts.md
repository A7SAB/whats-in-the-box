# Pieces and counted stock

[Wiki](../README.md) › Understand the inventory

The inventory can follow something in two ways: piece by piece, or by counting. The category decides which one. It is the most important choice that you make while setting up, because it changes what happens when somebody takes something.

## The difference

| | Piece by piece | Only counted |
| --- | --- | --- |
| **Also known as** | Individual assets | Counted stock, consumables |
| **Good for** | Firewalls, switches, laptops, drills | Cables, pens, paper, screws |
| **The inventory knows** | Which one it is, where it is, and who has it | How many are in each place |
| **Has a number, such as #1** | Yes | No |
| **Can have a serial number** | Yes | No |
| **Quantity** | Always one | Any whole number |
| **When somebody takes one** | It asks who it is for and what for, and expects it back | It lowers the number, and that is all |
| **Its history** | Of this one piece | Of the whole amount |

## Which one should you choose?

```mermaid
flowchart TD
  Q1{"Do people<br/>bring it back?"} -- "Yes" --> P["Piece by piece"]
  Q1 -- "No, it is used up" --> C["Only counted"]
  Q1 -- "It depends" --> Q2{"Would you ask<br/><i>which one</i> is missing?"}
  Q2 -- "Yes" --> P
  Q2 -- "No, only <i>how many</i>" --> C
```

| Thing | Choice | Why |
| --- | --- | --- |
| Firewall | Piece by piece | It has a serial number, and you want to know where each one is |
| Network cable | Only counted | Nobody brings back a cable, or asks which one it was |
| Laptop charger | Depends on you | Count them if people keep them. Follow them if you want them back |
| A set of 50 identical chairs | Only counted | You want to know how many are in each room, not which chair |
| Drill | Piece by piece | It goes out in the morning and comes back in the evening |

> [!NOTE]
> Counted things can still be borrowed. If Maya needs 10 cables for a trade fair and returns them, open the cable, select **Borrow some, or give them to somebody**, and the inventory expects those 10 back.

## The same action, two results

Sara takes one firewall and two cables from Box A-02.

**Before**

| Item | Box A-02 | With Sara |
| --- | ---: | ---: |
| FortiGate 60F #1 | 1 | |
| Ethernet cable Cat6, 2 m | 20 | |

**After**

| Item | Box A-02 | With Sara |
| --- | ---: | ---: |
| FortiGate 60F #1 | 0 | 1, for “Repair” |
| Ethernet cable Cat6, 2 m | 18 | |

The firewall didn't disappear. It is *in use*, and it belongs in Box A-02. The two cables did disappear: the total went from 35 to 33.

This is why the choice matters. If your firewalls are only counted, the inventory treats a borrowed firewall as used up. Nobody is reminded to bring it back, and there is no name to ask.

## Serial numbers

A serial number belongs to one piece. The category decides whether people are asked for it: not at all, optional, or required.

- **Two pieces can't have the same serial number.** The application compares them without looking at capitals, across all categories.
- **Leave it empty if you don't know it.** An empty field can be found later with the filter **Serial number: Missing**. “Unknown” or “n/a” can't. You can type it only once anyway, because the second “n/a” is refused as a duplicate.

## Changing your mind

**From counted to pieces.** Say your 5 laptops were entered as an amount:

1. Edit the category and set **How things are followed** to **Piece by piece**. What exists doesn't change yet.
2. Open the item and select **Split into pieces**. You get five pieces, each in the place where it was.

Pieces that are out at that moment aren't split. They stay in the old record until they are back.

**From pieces to counted.** You can change the category, and new things are then counted. Existing pieces stay pieces, because joining them would throw away their serial numbers and their history.

> [!WARNING]
> There is no “undo” for **Split into pieces**. You would have to delete the pieces one by one and add the amount again. Look twice at the number before you select it.

## When the application refuses

| You try to… | You see | What to do |
| --- | --- | --- |
| Give a piece a quantity of 2 | “FortiGate 60F #1” is one piece, so there can only be 1. Add the others as pieces of their own. | Open the model and select **Add more** |
| Add a serial number to a cable | “Cables” is only counted, so it has no serial numbers. | Leave the field empty, or change how the category is followed |
| Require serial numbers in a category that has pieces without one | Some items in this category have no serial number, or share one. Correct them first. | Open each model and use **Fill in serial numbers**, then change the category |
| Split 250 pieces at once | You can split up to 200 at a time. | First ask whether you want 250 pieces. If you do, take 50 off the amount, split the rest, and add 50 pieces with **Add more** |

In all four cases nothing is changed.

## Related subjects

- [Categories](../administration/categories.md) has the steps to set this.
- [What happens when stock moves](stock-and-loans.md) follows a piece and an amount through a working week.
