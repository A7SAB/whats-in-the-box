# How the inventory is organised

[Wiki](../README.md) › Understand the inventory

Everything in What's in the Box rests on a few ideas that build on each other. This page explains them with one firewall and a handful of cables. Once they are clear, the rest of the application explains itself.

## Six things to tell apart

People often use the word “item” for all of these. The inventory keeps them apart, because each answers a different question.

| Term | The question it answers | Example |
| --- | --- | --- |
| **Category** | What kind of thing is it? | Firewalls |
| **Model** | Which product is it? | FortiGate 60F, made by Fortinet, model number FG-60F |
| **Piece** (an individual asset) | Which one exactly? | FortiGate 60F **#1**, with serial number FGT60F-EXAMPLE-01 |
| **Counted item** (counted stock) | How many do we have? | Ethernet cable Cat6, 2 m: 35 pcs |
| **Stock record** | How many are in this place? | 20 of those cables in Box A-02 |
| **Location** | Where is it? | Equipment room, Cabinet A, Box A-02 |

Two more come into play only when you need them:

- A **version** answers “Which color or size?”. PLA filament exists in Black, Green, Red and White, and each has its own count.
- A **condition label** answers “How is it now?”. It is a word of your own, such as “Used” or “To be repaired”.

[Versions, attributes and condition labels](versions-and-conditions.md) explains both. And there is the **group**. It collects things for a purpose, such as “Spares”, and has no influence on anything else.

## From category to shelf

```mermaid
flowchart TD
  C1["Category<br/><b>Firewalls</b><br/>followed piece by piece"] --> M1["Model<br/><b>FortiGate 60F</b><br/>brand, model number, photo"]
  M1 --> P1["Piece <b>#1</b><br/>S/N …-01"]
  M1 --> P2["Piece <b>#2</b><br/>S/N …-02"]
  P1 -- "1 here" --> A2["Location<br/><b>Box A-02</b>"]
  P2 -- "1 here" --> B1["Location<br/><b>Box B-01</b>"]
  C2["Category<br/><b>Cables</b><br/>only counted"] --> M2["Model<br/><b>Ethernet cable Cat6, 2 m</b>"]
  M2 --> S2["Counted item<br/>35 pcs in total"]
  S2 -- "20 here" --> A2
  S2 -- "3 here" --> A1["Location<br/><b>Box A-01</b>"]
  S2 -- "12 here" --> B3["Location<br/><b>Box B-03</b>"]
```

Read it from the top. The arrows into the boxes are the **stock records**. Everything above them says *what* something is. Everything below says *where*.

### Category: the kind of thing

A category holds models that belong together. It also makes a decision for all of them: are they followed piece by piece, or only counted? A model can have its own answer, if it is an exception. And the category decides what people are asked for when they add something, such as a serial number.

### Model: what is the same for all of them

You own two FortiGate 60F firewalls. They have the same brand, the same model number and the same photo. The inventory keeps these details once, in the **model**. When you correct the brand, it is correct for both.

A model also has [settings](../inventory/model-settings.md): how it is followed, when it runs low, and what else is worth knowing about it.

In the database this table is called `product`. On the screen it is always “model”.

### Piece: one single thing

The two firewalls are not the same thing, though. One is in Cabinet A, the other in Cabinet B, and each has a serial number. So each is a **piece** with a number of its own: FortiGate 60F #1 and #2.

The inventory hands out these numbers and never uses one twice, not even after a piece was deleted. “#1” therefore always means the same device, in the history as well.

### Counted item: only the amount matters

Nobody needs to know where cable number 14 is. For cables, the inventory keeps no pieces, only an amount for each place. If a model has versions, condition labels or batches, there is one counted item for each combination. The screen calls these *records*.

For some things even the amount is too much. Then the inventory keeps only a word, such as “Running low”: see [Only a label](pieces-and-counts.md#only-a-label).

### Stock record: this many, in this place

This is the link between a thing and a place. The cables have three stock records:

| Item | Location | Quantity |
| --- | --- | ---: |
| Ethernet cable Cat6, 2 m | Equipment room, Cabinet A, Box A-01 | 3 |
| Ethernet cable Cat6, 2 m | Equipment room, Cabinet A, Box A-02 | 20 |
| Ethernet cable Cat6, 2 m | Equipment room, Cabinet B, Box B-03 | 12 |
| | **Total** | **35** |

**The total isn't stored anywhere.** The inventory adds up the stock records each time it shows you a number. That is why the total can never disagree with the places. If the total is wrong, one of the places is wrong, and you can go there and count.

A piece has a stock record as well. Its quantity is 1 where it is. When somebody takes it, the quantity becomes 0, and the record stays: this is how the inventory still knows where the piece belongs.

### Location: the physical place

A location is a real place that you can walk to: a room, a cabinet, a box. It has a number and can have a printed label. [How locations work](locations.md) explains the levels.

### Group: a set with a purpose

“Branch opening kit” may hold two laptops, a firewall and a switch. They come from different categories and lie in different places. A group ties them together so that you can find them, or print a report of them. One thing can be in several groups. Deleting a group never deletes what is in it.

## What you see on the screen

This is one piece, as Omar sees it:

![The page of FortiGate 60F #1, with its availability, place, details and history](../../docs/images/manual-piece.png)

- **1** The name of the model and the number of the piece.
- **2** Its state and its serial number.
- **3** Its place, with a way to change it.
- **4** The details. Brand and model number come from the model, so they are the same for #2.
- **5** What happened to this piece. Only people who may read the audit log see this part.

And this is a counted item. It has no number, and there is an amount for each place instead of one place:

![The page of the Ethernet cable, with a total of 35 and the amount in each of three boxes](../../docs/images/manual-counted.png)

## Category, group or location?

It is tempting to make a category “Spares” or a group “Cabinet A”. These three questions keep things tidy:

- *What is it?* That is the **category**. It never changes: a firewall stays a firewall.
- *Where is it?* That is the **location**. It changes when somebody carries it.
- *What is it for?* That is a **group**. It changes with your plans.

So a spare firewall in Cabinet A is in the category Firewalls, in the location Cabinet A, and in the group Spares.

## Common mistakes

| What people do | What happens | Better |
| --- | --- | --- |
| Create the models “FortiGate 60F office” and “FortiGate 60F spare” | The total is split over two models, and nobody knows how many there are | One model with two pieces, and the group “Spares” |
| Type “Laptop #3” as a name | The next one gets the wrong number, and the inventory adds its own #1 behind it | Name the model. The inventory numbers the pieces |
| Create the models “Filament red” and “Filament blue” | Two lines, two photos and two descriptions for the same thing | One model with [versions](versions-and-conditions.md) |
| Type the place in the name | The name is wrong as soon as somebody moves it | Choose the location |

## Related subjects

- [Pieces, counted stock and labels](pieces-and-counts.md) helps you choose how to follow something.
- [Versions, attributes and condition labels](versions-and-conditions.md) continues where this page ends.
- [What happens when stock moves](stock-and-loans.md) shows how these records change.
- [Database](../reference/database.md) has the same picture for developers, with every table.
