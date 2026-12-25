# Templates

[Wiki](../README.md) › Administration

You explained once that filament has a material and a color, that each color is counted by itself, and that opened spools don't count. For the next kind of filament, you don't want to do this again. A template keeps such settings, and fills them in when somebody adds something new.

**Everybody who may add items can use templates.** To change them, **you need** “Manage templates, and change what they lock”. Inventory Managers and Administrators have it.

## The templates that are there

These are for every category. The ready-made [packs](packs.md) have more, for one category each.

| Template | How it is followed | What it asks for | Condition labels | Warns |
| --- | --- | --- | --- | --- |
| **Chemical** | A count, with batches and expiry dates | CAS number, Hazard | Unopened, Opened, Almost empty, None | At 1, and 30 days before the date |
| **Clothing** | A count for each size | Size | | At 2 of a size |
| **Consumable** | Only a label | | Exists, Running low, None | When the label says so |
| **Device** | Each piece | Warranty until | Good, To be repaired, Broken | 30 days before the warranty ends |
| **Filament** | A count for each color | Material, Diameter, Color | Unused, Used, Almost empty, Do not have | At 1 of a color |
| **Tool** | A count, and it comes back | | Good, To be repaired, Broken | |

They are a start, not a rule. Change them, or delete those that you don't need.

## A template is copied

This is the most important thing to know about templates:

```mermaid
flowchart TD
  T["Template <b>Filament</b><br/>warns at 1"] -- "copied in May" --> A["Model <b>PLA filament</b><br/>warns at 1"]
  T --> E["In June, you change<br/>the template to 3"]
  E -- "copied in July" --> B["Model <b>PETG filament</b><br/>warns at 3"]
  A --> A2["Still warns at 1"]
```

When somebody adds something, the settings are copied into the new model. After that, the two have nothing to do with each other. **Changing, archiving or deleting a template never changes what exists.** You can try things without risk.

To change a model that exists, open [its own settings](../inventory/model-settings.md).

## Use a template

There are two ways:

- Under **Add item**, choose the category. Templates for that category are under **Not in your list yet**. Those for every category are under **Start from a template**. If you typed a name first, it is kept.
- On the page **Categories and templates**, select **Use** beside the template. If it is for every category, you choose the category next.

Then give the new thing a name, unless the template has one. The page says which template it comes from.

## Make one from something you have

Under the settings of a model, **Save these settings as a template** keeps a copy for the next thing like it. If there is nothing new to save, you see “No new template was needed: there is one with these settings, or everything is as usual.”

Adding something doesn't make a template. A name with a few details needs none, because the item itself remembers what to ask.

## Make or change a template

Open **Administration**, or **Manage**, and then **Categories and templates**. Each category shows its own templates, and those for every category are at the bottom. Select **Add template** at the top or beside a category, or the name of a template.

![The form of the template Filament, with its name, category, settings and what is locked](../../docs/images/manual-template-form.png)

1. Give it a name (**1**) that people recognise, such as *Filament*.
2. Choose where it is offered (**2**): in one category, or **Every category**.
3. Fill in the settings (**3**). They are the same as those [of a model](../inventory/model-settings.md).
4. For each part, choose what happens on new models (**4**): see below.
5. Under **Details and a picture to fill in**, you can add a brand, unit, description or picture. This is useful for things that are nearly the same, such as all spools of one maker.
6. Select **Save**.

A template never holds a quantity, a place, a serial number or a person.

### Suggested or locked

| Choice | What people can do |
| --- | --- |
| **Suggested: can be changed for each item** | They see the setting, and can change it. This is the normal case |
| **Locked: stays as it is here** | They see it in gray, with the reason. Only people who manage templates can change it |

Lock something if your organisation depends on it. For example, a school lab must know the batch and the expiry date of each chemical. Then lock **Keep batches apart**, and nobody can leave it out by mistake.

> [!WARNING]
> A lock is copied too. If you take it out of the template later, models that were made before stay locked. Open the settings of each one to change them.

### Change a template that was used

You see “1 item was made with this template. It stays as it is. Your changes apply only to new items.” There are two buttons:

- **Save for new items** changes this template.
- **Clone instead** leaves it, and makes a second one with your changes. If you didn't change the name, it is called, for example, “Filament (copy)”.

## Remove a template

- **Delete** removes it for good. “Deleted Filament. What was made with it is still there.”
- **Archive** only hides it from the form **Add item**. You can restore it later.

## Messages

| Message | Cause | What to do |
| --- | --- | --- |
| “There is already a template with this name in this category.” | Capitals make no difference | Choose another name, or change the one that exists |
| ““Drones” is used by templates, so it can't be deleted. Move those templates first, or archive it instead.” | You delete a *category* that still has templates | Open its templates, and choose another category for them. Or delete them |
| “You don't have access to this” | Your role can use templates, but not change them | Ask an administrator for the permission |

The settings themselves can also be refused. [Settings of a model](../inventory/model-settings.md#when-the-settings-are-refused) explains those messages.

## Share templates

A [pack](packs.md#share-your-own-lists) can hold templates, so another branch can use yours. Pictures aren't included.
