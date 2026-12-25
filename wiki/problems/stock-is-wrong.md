# The number is wrong, or something is missing

[Wiki](../README.md) › Troubleshooting

The inventory says 20, and there are 15 in the box. That happens everywhere, and it isn't a disaster. This page helps you to find out what happened, and to correct it in a way that the next person understands.

## Correct it in one minute

1. Scan the box, and select **Check**.
2. Type what you really see, and select **Save the check**.

The number is right again, and the history says “Found while checking”. If you want to know the reason, look first and correct afterwards.

## Find out what happened

```mermaid
flowchart TD
  A["The box and the inventory<br/>don't agree"] --> B{"What is it?"}
  B -- "A piece, such<br/>as a laptop" --> C["Open its page. It says<br/>where it should be,<br/>or that somebody has it"]
  B -- "An amount, such<br/>as cables" --> D["Open its page, and look<br/>at the other places"]
  C --> E{"Still not<br/>found?"}
  D --> E
  E -- "Yes" --> F["Ask somebody who can read<br/>the history of the item"]
  F --> G["Correct it with <b>Check</b>"]
  E -- "No" --> H["Put it back, or<br/>record where it is"]
```

## The most common causes

| What you find | What probably happened | What to do |
| --- | --- | --- |
| Fewer than there should be | Somebody took some, and didn't record it | **Check** the box |
| More than there should be | A delivery was put on the shelf without **Add** | **Check** the box, or add the delivery with **Add** |
| Too many in one box, and too few in another | Somebody carried them over, and didn't use **Move** | **Move to another location** |
| **The total is twice as high** | Somebody carried counted things to another box, and used **Put**. That adds them a second time | **Check** both boxes |
| A laptop is “available”, but not there | Somebody took it without recording it | Ask around. When you know who has it, take it for them: **Take**, **Somebody else** |
| A laptop is in the box, but “in use” | It was put back without recording it | Scan the box, select **Put**, and choose it |
| “2 left” in a warning, but there are 3 | One has a condition that [doesn't count](../concepts/versions-and-conditions.md#condition-labels-how-something-is-now), such as “Used” | Nothing |
| One color is too high, and another too low | Somebody used the wrong line when taking or putting | **Check** the box, and correct both |
| The total is lower than the sum of what you see | Some of it is a [personal thing](../everyday/my-items.md#things-of-your-own), or was given away for good. Neither is counted | Nothing |
| A model is there twice | Somebody added it under another name | [Join them, or combine two colors](../inventory/changing-and-removing.md#two-models-are-really-one) |
| Numbers changed for many things at once | An import replaced them | Look for “Import” in the audit log. See below |

## An import has changed everything

An import **replaces** quantities. If somebody imported an old file, many numbers are wrong at once.

1. In the audit log, choose the section **System and reports** and the kind **Import and export**. It says who did it, and when.
2. If it was today, and few people have worked since then, an administrator can [restore a backup](../administration/backups.md#restore-a-part) from before.
3. If a lot has happened since, correct it by hand instead. A restore would also take back the work of the others.

## The catalogue says something else than you expect

Sometimes nothing is wrong, and you only see a part:

- **Is a filter on?** The line above the list says, for example, “3 of 5”. Clear the filters.
- **Is the place a cabinet?** What is in its boxes isn't counted for the cabinet itself. Choose **All of Cabinet A**.
- **Is it archived?** Look under **Archived items**.
- **Was anything of it ever added?** If not, look under the link “never added”.

## Keep it right

- **A label on every box.** People record what is easy to record.
- **Check a box each week,** in turn. With twelve boxes, each is checked four times a year, and it takes three minutes.
- **Look at “Never checked”.** The page of each place says when somebody last counted it.
- **Don't blame people** for a wrong number. Otherwise they stop reporting it.
