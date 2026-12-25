# Categories

[Wiki](../README.md) › Administration

A category is more than a heading in a list. It decides how its things are normally followed, and what people are asked for when they add one. A few minutes here save a lot of cleaning up later.

**You need** the permission “Manage categories and groups”. Standard Users have it too, and find the page under **Manage** instead of **Administration**.

A new installation has six categories to start with. Change or remove them as you like, or add a [pack](packs.md) for your kind of organisation.

## Add or change a category

Open **Categories and templates**, and select **Add category**, or the name of one that exists. The page also shows the [templates](templates.md) of each category.

![The form for a category, with its name, how things are followed, what people are asked for, and extra details](../../docs/images/manual-category-form.png)

1. Give it a name (**1**), such as *Firewalls*. Use the plural, because it holds many.
2. Choose an icon and a colour. A picture of your own, or a logo from a pack, replaces the icon.
3. Choose how things are followed (**2**).
4. Choose what people are asked for (**3**).
5. Add details of your own, if you need them (**4**).
6. Select **Save category**.

## How things are followed

| Choice | Use it for | When somebody takes one |
| --- | --- | --- |
| **Piece by piece** | Firewalls, laptops, tools | The inventory asks who and what for, and expects it back |
| **Only counted** | Cables, pens, screws | The number goes down, and that is all |

**This choice matters more than all the others.** If it comes back, choose piece by piece. [Pieces, counted stock and labels](../concepts/pieces-and-counts.md) has a decision tree and examples.

**It is the usual answer, not a law.** One model can be followed in another way than its category, or with only a label. That is a [setting of the model](../inventory/model-settings.md). So don't make a second category “Tools, counted”.

> [!WARNING]
> If you change this later, things that exist already **stay as they are**. Laptops that were counted don't turn into pieces by themselves. Open each one, and use [**Split into pieces**](../inventory/quantities-and-moving.md#split-an-amount-into-pieces).

## What people are asked for

Only the name is always needed. For the description, brand, model number, part number and serial number, choose one of three:

| Choice | What people see |
| --- | --- |
| **Don't ask** | Nothing. The form is shorter |
| **Optional** | The field is there, and can stay empty |
| **Must be filled in** | They can't save without it |

**Require as little as you can.** Imagine a colleague with a firewall in one hand and a phone in the other. If the form insists on a part number that they can't find, they type `x`. An empty field is honest, and you can find it with a filter. An `x` looks like an answer.

Only things that are followed piece by piece can have serial numbers.

## Extra details

Add questions that only make sense for this category:

| Category | Useful details |
| --- | --- |
| Firewalls, Switches | MAC address (text), Support until (date) |
| Laptops | Warranty until (date), Memory in GB (number) |
| Tools | Next inspection (date) |

Each detail is a text, a number or a date, and belongs to one piece. The search finds them too. For a date, you can fill in **Warn this many days before**. It then appears under [Needs attention](../inventory/needs-attention.md) in time.

**A detail or an attribute?** A detail is asked for each piece in the whole category. If only some models need the question, or if each answer should have its own count (such as a size), use an [attribute](../concepts/versions-and-conditions.md#attributes-facts-worth-knowing) of the model.

If you remove a detail from the category, the answers that people typed are no longer shown.

## Remove a category

- **Delete** works if nothing has ever used it, and it has no [templates](templates.md).
- **Archive** works if no items are left in it. It leaves the lists, and the history stays correct.

If there are still items in it, you see “… still has items in it. Move or archive them first.” Filter the catalogue by this category to find them. Then change their category under **Edit**, **Category, photo, brand and more**, or archive them.

**Where is my new category?** The dashboard and the filter show only categories with something in them. In the form **Add item** and on this page, you see all of them.

## Messages

| Message | Cause | What to do |
| --- | --- | --- |
| “There is already a category with this name.” | Capitals make no difference. It may be archived | Use that one, or choose another name |
| ““Drones” is used by templates, so it can't be deleted. Move those templates first, or archive it instead.” | New things could still be made in this category | Open its [templates](templates.md), and choose another category for them. Or delete them |
| “Only things followed piece by piece can have serial numbers.” | You required serial numbers in a category that is only counted | Change one of the two |
| “Some items in this category have no serial number, or share one. Correct them first.” | You want to require serial numbers, but existing pieces don't have one | In the catalogue, choose the category, and set **Serial number** to **Missing**. Fill them in, and try again |

In all of these cases the category stays as it was.
