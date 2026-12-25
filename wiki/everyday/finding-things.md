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

The search looks in names, versions and attributes, brands, model and part numbers, serial numbers, descriptions, notes, extra details, categories, groups and places. Capitals don't matter.

**Nothing found?** The search doesn't correct typing mistakes, and doesn't know that a “patch cable” is a network cable. Try one short word, or only a part of it. If the thing was archived, or given away for good, it isn't in the normal list either: see [below](#why-cant-i-find-it).

## Read the catalogue

The catalogue lists everything. Each model has one line.

![The catalogue with its filters at the top, and the list below with totals and places](../../docs/images/manual-catalogue.png)

- **1** Take this list out as a file for Excel. You only see this if your account may export.
- **2** The filters.
- **3** How many you are looking at.
- **4** There is more than one piece of this model. Select “2 pieces” to see each one, with its own place and state.
- **5** This model is running low. If it has versions, the line says which, such as “Red: low”.
- **6** Make a report of what you ticked.

**A line can say more.** If there are several lengths, colors and so on, each has a line of its own, with what is different, how many there are, and where: “Length 1m, 5 pcs”. If there are more than twelve, the last line leads to the rest. If some are in an unusual state, you see “2 Used”. And for things that nobody counts, there is a word such as **Exists** where the number would be.

The place is written from large to small: the room, then the cabinet, then the box. If something is in several places, each place shows its own number. The cables below “35 pcs” are 3 in Box A-01, 20 in Box A-02 and 12 in Box B-03.

Select a column heading to sort by it. Select it again for the opposite order.

## What the states mean

| You see | It means | Can you take it? |
| --- | --- | --- |
| **Available** | It is in its place | Yes |
| **In use** | Somebody has it and will bring it back | Not from the shelf. Ask for it |
| **Used by someone** | The same, but you may not see the name | Ask the person who looks after the inventory |
| **Low** | It has reached its warning level | Yes, and tell somebody to order more |
| **Refill Box A-01** | This box is nearly empty, but there is more in another | Yes. Take it from the other one if you can |
| **We don't have this**, or **We don't have: Red** | It ran out | No |
| **Exists**, **Running low** | Nobody counts it. This is what the last person said | Yes. Then say how it is now |
| **To be repaired**, and others | Its condition. Some of these stop you from taking it | The page of the item says so |
| **Personal** | It belongs to a person, not to the organisation | Only its owner or a manager can |

## Filter the list

Filters answer questions such as “Which laptops are free?” or “What is in Cabinet A?”. On a phone, select **Filters** first.

| Filter | What it is good for |
| --- | --- |
| **Category**, **Brand**, **Model**, **Group** | One kind of thing |
| **Location** | One place, or a whole cabinet or room. Choose **All of Cabinet A** to include its boxes |
| **Stock** | **Available**, **In use**, **Running low**, **None left** or **Never added**. With permission also **Given out** |
| **Condition** | One label, such as **Used**. Or everything that **Can't be used now** |
| **Attribute** | One fact, such as **Color: Green** or **Material: PLA** |
| **Serial number** | **Missing** shows what still has to be filled in |

**Condition** and **Attribute** are only there if something has one. A text that has more than 100 different answers isn't in the list. Search for it instead.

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
  D -- "No" --> N{"Is there a link<br/><b>never added</b>?"}
  N -- "Yes" --> N1["The model is prepared, but<br/>nothing was ever put in"]
  N -- "No" --> E{"Was it given<br/>away for good?"}
  E -- "Yes" --> E1["A manager finds it<br/>under Given out"]
  E -- "No" --> F["Search the audit log,<br/>or add it"]
```

**Archived items** and, for example, “3 never added” are links beside the list. Anybody can look there. The catalogue leaves out models that nothing was ever added to, so that a long list from a [pack](../administration/packs.md) doesn't hide what you really have. **Given out** and the audit log are for managers and administrators.

## The dashboard

Select the name at the top left to open it.

![The dashboard of the example organisation](../../docs/images/manual-dashboard.png)

Under the search box (**1**) are the categories that have something in them, each with the number of things on the shelves (**2**). Select one to see the list. **Needs attention** (**3**) counts what to buy, refill, repair or replace: see [What needs attention](../inventory/needs-attention.md). **Recently added** (**4**) helps you find what was just delivered.

The dashboard also reminds you of things that you have had for a long time, and shows managers what they should ask back.
