# Make reports

[Wiki](../README.md) › Manage the inventory

A report is a list on A4 paper. Use one for a meeting, for an insurance company, or to walk along the shelves with a pen. If you want to calculate with the numbers, [export a file for Excel](import-and-export.md#export) instead.

**You need** the permission “Make reports and export to CSV”. All roles have it, except View Only. To send a report from the server, you also need “Send reports by email”.

## Make a report

1. Choose what is in it. There are two ways:
    - Tick things in the catalogue. Your ticks stay while you search and filter. Then select **Report**.
    - Or filter the catalogue until it shows what you want, and select **Report on all of these**.
2. Choose the details, and how to group them.
3. Select **Update the preview**. You see the pages as they will be.
4. Select **Open to print**, **Save PDF** or **Share**.

A report can have 1,000 items. If you ticked nothing, the page asks “Which items? Tick them in the list first.”

## Choices

| Choice | What it does |
| --- | --- |
| **Details to include** | The columns. A column in which everything would be empty is left out by itself |
| **Version**, **Condition**, **Batch and expiry date** | Columns for things that have them. Other attributes are under **Other details and attributes** |
| **Group by** | A heading for each category, model, group or location |
| **Layout** | **Table** is compact. **One block per item** has room for photos |
| **Paper** | Upright or sideways. **Best fit** decides from the number of columns |
| **Site name, totals, who made it and when** | For a report that leaves the building |
| **Text under the title** | A sentence for the reader |
| **Empty tick box beside every item** | To check by hand |
| **Lines for name, signature and date** | At the end |

## Example: count everything once a year

1. In the catalogue, clear all filters, and select **Report on all of these**.
2. Group by **Location**. The order on paper then matches your walk.
3. Tick **Empty tick box beside every item** and the lines for a signature.
4. Print it, and walk along the shelves. Write down what differs.
5. For each box with a difference, scan the label and [check it](../everyday/scanning.md#check-what-is-really-there).

With a phone in your hand, you can skip the paper and check each box straight away. The paper is useful when a signature is needed.

## Example: a shopping list

There is a ready one. On the dashboard, under **Needs attention**, select **See everything**, and then **Shopping list**. It has everything that ran out or runs low, and leaves out what you can refill from another box. [What needs attention](needs-attention.md#make-a-shopping-list) has more.

For other columns, such as the brand or a photo, set the filter **Stock** in the catalogue to **Running low**, and select **Report on all of these**.

## Send a report by email

What you can do depends on whether an administrator has [set up email](../server/email.md) on the server.

**The server can send email.** Below the choices, type the address, up to 10 with commas between them. Change the text if you like, and select **Send with the PDF**. The report is sent within a minute.

**It can't.** On a phone, select **Share**, and choose your mail app. On a computer, save the PDF, and attach it to an email yourself.

| Message | Cause | What to do |
| --- | --- | --- |
| “Reports can only go to: example.com” | An administrator allows only some domains, so that lists don't leave the organisation | Use an address in that domain, or ask for the [setting](../administration/settings.md) to be changed |
| “Email isn't set up on this server.” | The settings for email are missing | Save the PDF, and attach it yourself |

You can send 20 emails in an hour. If the mail server doesn't answer, the application tries again for about five hours.

## A report with names

A normal report can have the detail **In use by**. If you may not see names, it says “someone” there.

For managers there is a separate report that lists only what people have, with lines for signatures: see [Follow who has what](who-has-what.md#make-a-report).
