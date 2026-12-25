# Find something

[Wiki](../README.md) › Everyday use

You are looking for a cable, and there are six boxes. This page shows how to find the right one from a desk or on a phone, and how to read what you find.

## Search

Type a part of the name in the search box at the top of any page, and press Enter.

| You type | You find | Why |
| --- | --- | --- |
| `cat6` | Both Ethernet cables | It is a part of their names |
| `forti a-02` | FortiGate 60F #1 only | With several words, all of them must match. This one is a FortiGate **and** is in Box A-02 |
| `example-02` | FortiGate 60F #2 | It is a part of its serial number |
| `#4` | The page of Box A-02 | A `#` with a number opens the place with this number. `box 4` does the same |

The search looks in names, brands, model and part numbers, serial numbers, descriptions, notes, extra details, categories, groups and places. Capitals don't matter.

**Nothing found?** The search doesn't correct typing mistakes, and doesn't know that a “patch cable” is a network cable. Try one short word, or only a part of it. If the thing was archived, or given away for good, it isn't in the normal list either: see [below](#why-cant-i-find-it).

## Read the catalogue

The catalogue lists everything. Each model has one line.

![The catalogue with its filters on the left, and the list with totals and places](../../docs/images/manual-catalogue.png)

- **1** Take this list out as a file for Excel. You only see this if your account may export.
- **2** The filters.
- **3** How many you are looking at.
- **4** There is more than one piece of this model. Select “2 pieces” to see each one, with its own place and state.
- **5** This model is running low.
- **6** Make a report of what you ticked.

The place is written from large to small: the room, then the cabinet, then the box. If something is in several places, each place shows its own number. The cables below “35 pcs” are 3 in Box A-01, 20 in Box A-02 and 12 in Box B-03.

Select a column heading to sort by it. Select it again for the opposite order.

## What the states mean

| You see | It means | Can you take it? |
| --- | --- | --- |
| **Available** | It is in its place | Yes |
| **In use** | Somebody has it and will bring it back | Not from the shelf. Ask for it |
| **Used by someone** | The same, but you may not see the name | Ask the person who looks after the inventory |
| **Low** | The total has reached its warning level | Yes, and tell somebody to order more |
| **None left** | The total is 0 | No |
| **Personal** | It belongs to a person, not to the organisation | Only its owner or a manager can |

## Filter the list

Filters answer questions such as “Which laptops are free?” or “What is in Cabinet A?”. On a phone, select **Filters** first.

| Filter | What it is good for |
| --- | --- |
| **Category**, **Brand**, **Model**, **Group** | One kind of thing |
| **Location** | One place, or a whole cabinet or room. Choose **All of Cabinet A** to include its boxes |
| **Stock** | **Available**, **In use**, **Running low** or **None left**. With permission also **Given out** |
| **Serial number** | **Missing** shows what still has to be filled in |

Filters work together with each other and with the search. Category *Laptops* and Stock *Available* gives you the laptops that you can take now.

**Do you use the same filter every week?** Select **Save this filter** and give it a name. It appears at the top of the catalogue, for you only. The cross beside it removes it. You can keep 30.

## Why can't I find it?

```mermaid
flowchart TD
  A["You are sure that it exists"] --> B{"Is a filter still on?"}
  B -- "Yes" --> B1["Clear the filters"]
  B -- "No" --> C{"Does a shorter<br/>word find it?"}
  C -- "Yes" --> C1["It was a spelling difference"]
  C -- "No" --> D{"Is it under<br/><b>Archived items</b>?"}
  D -- "Yes" --> D1["Open it and select Restore,<br/>if it is used again"]
  D -- "No" --> E{"Was it given<br/>away for good?"}
  E -- "Yes" --> E1["A manager finds it<br/>under Given out"]
  E -- "No" --> F["Search the audit log,<br/>or add it"]
```

**Archived items** is a link under the filters. Anybody can look there. **Given out** and the audit log are for managers and administrators.

## The dashboard

Select the name at the top left to open it.

![The dashboard of the example organisation](../../docs/images/manual-dashboard.png)

Under the search box (**1**) are the categories, each with the number of things on the shelves (**2**). Select one to see the list. **Running low** (**3**) is a shopping list that makes itself. **Recently added** (**4**) helps you find what was just delivered.

The dashboard also reminds you of things that you have had for a long time, and shows managers what they should ask back.
