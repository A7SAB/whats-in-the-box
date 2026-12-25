# How it fits together

[Wiki](../README.md) › Running the inventory

Everything else in this wiki rests on this page.

```mermaid
flowchart TD
  C["Category: Laptops"] --> M["Model: Notebook 14"]
  M --> P1["Piece #1, serial NW14-1021"]
  M --> P2["Piece #2, serial NW14-1022"]
  P1 --> L1["Place: Store room, Cabinet 1, Shelf A"]
  P2 --> U["In use by somebody"]
```

## Category, model, piece

- A **category** is the kind of thing: Laptops, Firewalls, Stationery. It decides what people are asked for.
- A **model** is what several things have in common: the name, brand, model number and photo. You enter this once.
- A **piece** is one single thing, with its own number, place, serial number and user.

Five identical laptops are one model with five pieces. You never type the brand five times.

## Two ways to follow things

The category decides which one is used.

| | Piece by piece | Only counted |
| --- | --- | --- |
| For | Laptops, switches, drills | Pens, cables, paper |
| What is kept | Each one on its own | An amount for each place |
| Serial numbers | Yes, if the category asks for them | No |
| Taking one | Asks who it is for | Only lowers the number |

**Not sure?** Does it matter *which one* somebody has? Then piece by piece. If only *how many* matters, count them.

## Places

A place has up to three levels: a room, a cabinet, rack or shelf in it, and a shelf, box or drawer in that. Only the room is needed. Every place has a number and can have a QR label. See [Locations](locations.md).

## Groups

A group collects things from any category, for example “New branch kit”. Something can be in several groups, or in none. Groups don't change how things are counted. See [Groups](groups.md).

## Category, group or location?

- *What is it?* Use the **category**.
- *Where is it?* Use the **location**.
- *What is it for, or which set does it belong to?* Use a **group**.

## See also

[Adding items](adding-items.md) · [Categories](../administration/categories.md) · [Words](../words.md)
