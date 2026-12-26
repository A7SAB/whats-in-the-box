# Versions, attributes and condition labels

[Wiki](../README.md) › Understand the inventory

You have ten spools of filament, in four colors, and two of them are already opened. Are those ten different things, four, or one? This page explains how the inventory keeps them together under one name, and still knows how many red ones are left.

## Three questions, three answers

| Question | The answer is | Example |
| --- | --- | --- |
| What is worth knowing about it? | An **attribute** | Material: PLA. Diameter: 1.75 mm. Color: Black |
| Which kind of the same thing is it? | A **version** | Black, Green, Red, White |
| How is it at the moment? | A **condition label** | Unused, Used, Almost empty |

None of them is needed. A network cable has a name and a number, and that is enough. Add one of these when somebody asks a question that the inventory can't answer yet.

```mermaid
flowchart TD
  M["Model<br/><b>PLA filament</b><br/>Material: PLA<br/>Diameter: 1.75 mm"] --> V1["Version<br/><b>Black</b>"]
  M --> V2["Version<br/><b>Red</b>"]
  M --> V3["Version<br/><b>White</b>"]
  V1 --> A1["<b>Unused</b><br/>3 spools"]
  V1 --> A2["<b>Used</b><br/>1 spool"]
  V2 --> A3["<b>Unused</b><br/>1 spool"]
  V3 --> A4["<b>Unused</b><br/>1 spool"]
  V3 --> A5["<b>Used</b><br/>1 spool"]
```

Green is left out here, to keep the picture small. The inventory keeps an amount of its own for each box at the bottom. Everything above that is added up from them.

## Attributes: facts worth knowing

An attribute is what the screen calls a **detail**: a question with a name, such as *Material*, and an answer, such as *PLA*. You choose which attributes a model has. For each, you also say how far one answer reaches:

| It is… | What it means | Example |
| --- | --- | --- |
| **The same for all of them** | You fill it in once, for the model | Material of the filament |
| **Can differ, each counted apart** | Each answer is a version | Color of the filament, size of a glove |
| **Different for each piece or amount** | You fill it in for each one | “Warranty until” of a laptop |

An attribute has a kind: text, number, date, a list to choose from, a color, or yes or no. If you don't choose one, it is a text, so `12m` works. Whatever people typed before is offered as a button the next time, so nobody writes “Grey” one day and “gray” the next. If an attribute was a number, and somebody types `12m`, it becomes a text everywhere. Nothing that was filled in is lost.

**The name is shared, the answers aren't.** If a model has the attribute “Color”, every other model can use the same one. That is why the catalogue can show everything that is green. But each item only offers what was chosen or typed for that item: the “Type” of a cable never offers the types of a drill bit.

> [!NOTE]
> Attributes look like the [extra details of a category](../administration/categories.md#extra-details), and answer the same need. An extra detail is asked for *every* piece in the category. An attribute belongs only to the models that you give it to, and it can make versions.

## Versions: the same thing in several kinds

A version is one combination of answers: *Red*, or *Blue, M* for a shirt with a color and a size. You can use as many attributes as you need, and leave out the answers that you don't know. One that is **always asked** can't be skipped when somebody adds more.

**Each version has its own count, its own places, and if you like its own alert.** What they share is the model: the name, the brand, the photo and the settings. “PLA filament” is one line in the catalogue, with a line for each version below it, which shows what is different.

### Version, model or piece?

| You have… | Make it… | Why |
| --- | --- | --- |
| The same shirt in S, M and L | One model with **versions** | People ask “Is there an M?”, but they look for the shirt |
| A 2 m cable and a 5 m cable | Versions, or two models. Both work | With versions, you see all lengths together. With two models, each has a description of its own |
| A FortiGate 60F and a FortiGate 100F | **Two models** | They have different model numbers and different descriptions |
| Three laptops of the same model | One model with three **pieces** | They are the same kind. You want to know which one Sara has |

If you made a model for each color before you knew this, you can [combine them](../inventory/versions.md#combine-models-into-one) later. Counts, places, history and printed labels stay.

## Condition labels: how something is now

A condition label is a word of your own for the state that something is in, such as *New*, *Opened* or *To be repaired*. Each model has its own list. In the inventory, a label is more than a word, because you also tell the application what it means:

| What you set | What it does | Example |
| --- | --- | --- |
| **It means: Fine** | Nothing special | Unused, Good |
| **It means: Running low** | It appears under **Buy** | Running low |
| **It means: We don't have it** | There is nothing left | None, Do not have |
| **Counts for the low alert** | Off: these are there, but don't help you when you run out | An opened spool. Two white spools, one of them opened, count as 1 |
| **Can't be taken while it has this label** | People see it, but nobody can take it | To be repaired, Broken |

**You can change the words, and nothing breaks.** The application looks only at the meaning. So your labels can be in your own language.

### A label for some of them

Two of five spools are opened now. You don't have to make new entries by hand. Open the item, say how many changed, and select the new label. The inventory splits the amount:

| | Unused | Used |
| --- | ---: | ---: |
| Before | 5 | 0 |
| After | 3 | 2 |

The total is still 5. [Change the condition](../inventory/quantities-and-moving.md#change-the-condition) has the steps.

## Batches: the same thing with different dates

Glue, medicine and batteries expire. Two deliveries of the same paste are the same version, but one expires in January and the other next year. If a model **keeps batches apart**, each delivery has a name (such as the number on the box) and a date, and its own amount. The inventory warns you before the date comes.

## Records: one for each combination

On the screen, you sometimes read “6 records, 10 spools”. A **record** is one version, with one condition, in one batch. It is the smallest thing that the inventory counts, and it has a page of its own.

This picture shows the model with all of them:

![The page of the model PLA filament: a part for each color, with its count, places and conditions](../../docs/images/manual-versions.png)

- **1** The total of all versions, opened spools included.
- **2** Adds a color that you didn't have before.
- **3** One version, with its count.
- **4** The amounts inside it, one for each condition. Select one to take, add or change it.
- **5** Only one unused red spool is left, and the alert is at 1. So this version is low, although there are ten spools in all.
- **6** Where all of this is chosen.

## Where the settings come from

You decide these things for a model, on the page [Settings](../inventory/model-settings.md). To avoid doing it again for each new model, there are [templates](../administration/templates.md): a saved set of settings that fills itself in when you add something. The application comes with six.

```mermaid
flowchart TD
  C["<b>Category</b><br/>counted, or piece by piece"] -- "applies, unless the<br/>model says otherwise" --> M["<b>Model</b><br/>its own settings"]
  T["<b>Template</b><br/>Filament"] -- "is copied once,<br/>when you add it" --> M
  M --> R["What people see<br/>and are asked"]
```

A template is **copied**. If you change the template next month, the models that were made with it stay as they are. This is on purpose: otherwise one click could change how a hundred models are counted.

## Common mistakes

| What people do | What happens | Better |
| --- | --- | --- |
| Give the attribute “Serial number” or “Condition” to a model | It works, but nothing checks it, and no alert uses it | Serial numbers have their own field. For the condition, use condition labels |
| Make versions of something that changes, such as “new” and “used” | A used spool would have to change its version | Use a condition label |
| Add ten attributes “to be complete” | Nobody fills them in | Start with none. Add one when somebody asks for it |

## Related subjects

- [Pieces, counted stock and labels](pieces-and-counts.md) explains the first choice of all: whether to count.
- [Settings of a model](../inventory/model-settings.md) has each field.
- [Colors, sizes and other versions](../inventory/versions.md) has the steps.
