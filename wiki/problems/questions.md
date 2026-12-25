# Questions people ask

[Wiki](../README.md) › Troubleshooting

## Using it

### Do I need an app on my phone?

No. The camera of your phone reads the label, and the inventory opens in your browser. You can save the address as a bookmark on the home screen of your phone.

### Does it work without internet?

Yes. It runs on a server in your own building. Your phone needs the Wi-Fi of the organisation, but the Wi-Fi doesn't need the internet.

### Can my colleagues see what I took?

They see that the firewall is in use, but not by whom. Your name is visible to the person who gave it to you, and to managers and administrators. [Who can see that you have it](../everyday/taking-and-putting-back.md#who-can-see-that-you-have-it) has the details.

### I took the wrong thing. How do I undo it?

On the page of the box, select **Undo what I just took**. It works for ten minutes. Later, open **My items**, and select **Put back**.

### I put it back in the box, but forgot to record it

Open **My items**, and select **Put back**. If you put it in another box, select **Somewhere else**.

### Why doesn't it ask who I am taking the cable for?

Cables are only counted. The application thinks that you use them up. If you want to bring them back, open the cable, and select **Borrow some, or give them to somebody**. [Pieces and counted stock](../concepts/pieces-and-counts.md) explains the difference.

### Do I get an email when I have to bring something back?

No. The dashboard shows it when you sign in.

### Why isn't something in the catalogue?

A filter may be on, it may be archived, or it was given away for good. [Why can't I find it?](../everyday/finding-things.md#why-cant-i-find-it) goes through the possibilities.

## Looking after it

### Can I undo a deletion?

No. An administrator can restore a backup, but that also takes back everything else since then. When you aren't sure, archive instead.

### Can I change the number of a box?

No, on purpose. The number is on the label, and it must always mean the same box. You can give the box any name.

### Do I need new labels after I moved a box?

No. The label opens the page of the box, wherever it is. Only the printed text is old.

### What happens to the numbers when I delete piece #2?

Nothing gets the number 2 again. The next new piece is #4, if there were three. Otherwise the history of the old #2 would suddenly belong to another device.

### Can it order things, or keep prices?

No. It answers three questions: what do we have, how many, and where is it? You can write a price in the notes, or add an extra detail to the category.

### Can I use it in Arabic?

You can type names and notes in Arabic, and they print correctly on labels and in reports. The buttons and messages are in English.

## Running it

### How many people can use it at the same time?

It was built for one office or branch. Eight requests are answered at the same moment, and each takes a fraction of a second. That is enough for dozens of people. You can [raise it](../reference/configuration.md#performance-and-sessions).

### We have several branches. One server or several?

- **One server for all,** if they are connected by a VPN. Each branch is a room, or several.
- **One for each,** if they shouldn't see each other's things. The application can't hide a room from some people: everybody who can sign in sees everything.

### Can I connect it with our user accounts, such as Active Directory?

No. Accounts exist only in the application.

### Can another program read the data?

There is no interface (API) for it. The [export](../inventory/import-and-export.md#export) gives you a CSV file, also [from the command line](../reference/command-line.md#import-and-export), so a script can do it each night.

### What does it cost?

Nothing. It is free software, and [you may use and change it](../../LICENSE). You only need the server.

### Does it send data to anybody?

No. It has no statistics, no search for updates, and loads nothing from other servers. [What leaves the server](../reference/security.md#what-leaves-the-server) has the two exceptions that you start yourself.
