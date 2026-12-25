# How locations work

[Wiki](../README.md) › Understand the inventory

A location is a place where things can be. This page explains how rooms, cabinets, shelves and boxes relate to each other, what the numbers mean, and what happens to the contents when a place moves.

## Three levels

A location has up to three levels, from large to small:

| Level | On the form | Needed? | Examples |
| --- | --- | --- | --- |
| **1. Room** | Room | Always | Equipment room, Front office |
| **2. In the room** | Inside which cabinet, rack or shelf | No | Cabinet A, Rack 1, Tall shelf |
| **3. In that** | Its own name | No | Box A-02, Drawer 3, Shelf 2 |

This is the example equipment room:

```mermaid
flowchart TD
  R["Equipment room<br/>number 1"] --> CA["Cabinet A<br/>number 2"]
  R --> CB["Cabinet B<br/>number 6"]
  R --> TS["Tall shelf<br/>number 10"]
  CA --> A1["Box A-01<br/>number 3"]
  CA --> A2["Box A-02<br/>number 4"]
  CA --> A3["Box A-03<br/>number 5"]
  CB --> B1["Box B-01<br/>number 7"]
  CB --> B2["Box B-02<br/>number 8"]
  CB --> B3["Box B-03<br/>number 9"]
```

**Things can be at any level.** A box can hold cables, but a switch can also stand in Cabinet A without a box. In the example, two switches do. A small organisation can work with rooms only.

**Each place is a location of its own.** Cabinet A is one, and Box A-02 is another. What is in Box A-02 isn't counted as being in Cabinet A itself. To see everything in the cabinet and its boxes together, choose **All of Cabinet A** in the location filter of the catalogue.

### What if you have room, cabinet, shelf and box?

That is four levels, and the application supports three. You have two good ways to write it down:

| Your situation | Room | Inside which | Its own name |
| --- | --- | --- | --- |
| **You always look for the box.** Leave the shelf out, or put it in the name of the box | Equipment room | Cabinet A | Box A-02, or “Shelf 2, Box A-02” |
| **The shelf is what you look for first.** Let the cabinet and the shelf be one level | Equipment room | Cabinet A, shelf 2 | Box A-02 |

```mermaid
flowchart LR
  subgraph Reality
    direction TB
    r1["Equipment room"] --> r2["Cabinet A"] --> r3["Shelf 2"] --> r4["Box A-02"]
  end
  subgraph inventory ["In the inventory (second way)"]
    direction TB
    i1["Equipment room"] --> i2["Cabinet A, shelf 2"] --> i3["Box A-02"]
  end
  Reality ~~~ inventory
```

Most organisations are happiest with the first way. A cabinet door shows all its shelves at once, and the label on the box does the rest. Choose the second way for a tall rack or a long wall of shelves.

> [!WARNING]
> Choose one way for a room before you print labels. Changing it later means editing each box, and the text on the printed labels is then old. The QR codes keep working either way.

### The kind of a place

Under **What is it** you choose room or other place, cabinet, shelf, box or drawer. This is a description. It decides the name that a place gets when you don't type one, such as “Box 14”. It doesn't limit what you can put in, and the application doesn't stop you from calling a shelf a box.

## The number of a place

When you add a place, it gets a number, and that number is on its label: a large **4** for Box A-02.

- **It never changes**, whatever you rename or move.
- **It is never used again**, not even after the place was deleted.
- **It is unique in the whole inventory**, not only in a room.

This is what makes a printed label last. The label on Box A-02 doesn't say “go to Cabinet A”. It says “open place number 4”. When the box moves to another cabinet, number 4 moves with it.

Search for `#4` to open that place without a camera.

## How things are linked to a place

An item is never “in” a location by itself. Between the two is a **stock record**, which says how many of this item are in this place.

```mermaid
erDiagram
  ITEM ||--o{ STOCK_RECORD : "is kept as"
  LOCATION ||--o{ STOCK_RECORD : "holds"
  ITEM {
    string model "Ethernet cable Cat6"
    int number "empty when counted"
  }
  STOCK_RECORD {
    int quantity "20"
  }
  LOCATION {
    int number "4"
    string room "Equipment room"
    string cabinet "Cabinet A"
    string spot "Box A-02"
  }
```

It follows that:

- **One item can be in many places.** The cables are in three boxes, with three stock records.
- **One place can hold many items.** Box A-02 has a firewall, cables and Velcro straps.
- **There is one record for each pair.** Putting 5 more cables in Box A-02 raises the record from 20 to 25. It doesn't add a second record.
- **Moving a box doesn't touch the stock records.** They point at place number 4, and that is still the same place.

## What happens when a place changes

| You do this | What happens to the place | What happens to what is inside |
| --- | --- | --- |
| **Rename Box A-02** to “Firewalls” | New name, same number 4 | Nothing changes |
| **Move Box A-02 to Cabinet B** (edit it, and change the cabinet) | New place, same number 4 | Everything in the box comes along |
| **Rename Cabinet A** to “Cabinet North” | New name, same number 2 | Its boxes now say “Cabinet North”. Their numbers stay |
| **Rename the room** | New name, same number 1 | All cabinets and boxes in it follow |
| **Archive a box** | It leaves the lists. Nothing can go in or out | It must be empty first |
| **Delete a box** | It is gone, and its number is not used again | Only possible if nothing was ever kept in it |

Scan any label after such a change, and it opens the right place.

> [!WARNING]
> **Archive or delete the boxes before the cabinet.** The application checks whether a cabinet itself holds items. It doesn't check whether there are boxes in it. If you delete Cabinet A while its boxes still exist, the boxes stay, and still say “Cabinet A”. Nothing is lost, but the cabinet has no number or label of its own any more. Restore it, or add it again with the same name, to repair this.

## When a place is refused

The application compares the room, the cabinet and the name together, and ignores capitals.

**You add “box a-02” to Cabinet A, but there is a Box A-02 already**

- **What you see:** “This location already exists.”
- **What changes:** nothing. The form stays open with what you typed.
- **What to do:** use the existing box, or choose another name. Two boxes may have the same name when they are in different cabinets.

**You try to put Cabinet A inside Cabinet B**

- **What you see:** “There are boxes, drawers or shelves in this one, so it can't go inside another cabinet.”
- **Why:** the boxes of Cabinet A would end up at a fourth level.
- **What changes:** nothing.
- **What to do:** first move the boxes of Cabinet A somewhere else. An empty cabinet can go inside another.

[Manage locations](../inventory/locations.md) has the steps for each task, and the other messages.

## Naming places well

- **Name what people see.** If the cabinet has a sign with a “B” on it, call it Cabinet B.
- **Use one system.** With “Box A-01” and “Box A-02”, everybody finds A-03.
- **Keep the contents out of the name.** “Box with old firewalls” is wrong after the next clean-up. The page of the box shows what is in it.
