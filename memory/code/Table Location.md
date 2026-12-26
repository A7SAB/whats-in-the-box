---
generated: true
kind: table
app: inventory
tags: [code/table]
---

# Table Location

A place, from large to small: a room, a cabinet or rack in it, and a spot in that.

“Server Room”, “Cabinet 2”, “Drawer 3”. Only the room is needed. `cabinet` is what
the spot is in, so it is only filled in when there is a spot: a cabinet itself is a
spot in a room, like “IT Storage Room”, “Shelf A2”. `tidy` takes care of that.

Boxes and drawers are locations too, so their contents are ordinary stock.
The primary key doubles as the number printed on the QR label: it is never
reused, so an old label can't start pointing at a different box.

Defined in [inventory.models](inventory.models.md), line 245.

## Fields

| Field | Type | Points to | Details |
| --- | --- | --- | --- |
| `kind` | CharField |  | `max_length=10, default=Kind.PLACE` |
| `room` | CharField |  | `max_length=80` |
| `cabinet` | CharField |  | `max_length=80, blank=True` |
| `spot` | CharField |  | `max_length=80, blank=True` |
| `code` | CharField |  | `max_length=12, unique=True, default=new_code` |
| `checked_at` | DateTimeField |  | `null=True, blank=True` |
| `checked_by` | ForeignKey | [User](Table%20User.md) | `null=True, blank=True, PROTECT` |
| `is_archived` | BooleanField |  | `default=False` |

## Properties and methods

- `tidy`: “Room, Cabinet 2, nothing” is the cabinet itself, which is a spot in the room.
- `number`: see the code
- `short_name`: see the code
- `path`: The filled-in levels, from large to small.
- `inside`: Where the last level is: “Server Room, Cabinet 2”. Empty for a room.
- `within_room`: see the code

## Tables that point here

- [Loan](Table%20Loan.md), through `source`
- [Product](Table%20Product.md), through `alert_place`
- [Product](Table%20Product.md), through `usual_location`
- [Stock](Table%20Stock.md), through `location`
