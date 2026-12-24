# User guide

The pictures show made-up sample data.

## Sign in

Open the address you were given and enter your username or email and your password. With a new account you choose your own password first: at least 12 characters, and a few unrelated words work well.

**On your own phone, tick “Keep me signed in”.** Scanning then opens straight away for 30 days. Don't tick it on a shared computer. After five wrong passwords, wait 15 minutes.

## Find something

Type part of a name, brand, model, part number or place in the search box. Several words narrow it down: `cisco shelf a2`. In the catalogue you can also filter by category, brand, model, group, location, stock and missing serial numbers, all at the same time. Select a column heading to sort.

Do you use the same filters often? Select “Save this filter” and give it a name. It then stays at the top of the catalogue, only for you.

The catalogue has one line per model, with the total. Where there is more than one piece, select “5 pieces” under the name to see each of them.

<img src="images/catalogue.png" alt="The catalogue, with one model opened to show its five pieces" width="900">

The tag shows where something is, from large to small: the room, the cabinet or shelf, and the box or drawer. If it is in several places, each one shows its own count.

## Boxes, drawers and shelves

Point your phone's camera at a QR label and open the link. You see what is in there straight away, without signing in. The label on a thing shows what it is, whether it is in use, and where it belongs. To change something, select one of the three buttons and sign in; on your own phone, tick “Keep me signed in” and you're only asked once every 30 days.

<img src="images/phone-scan.png" alt="Three phone screens: a shelf without signing in, taking something from it, and My items" width="900">

- **Put:** start typing the name, choose the item, set how many, select Put. If it isn't in the list, select “Put in as new”. A photo helps whoever sorts it out later.
- **Take:** things that are used up, such as pens, are only counted down: set how many and select Take. For anything else, tick what you take and say who it is for (see below).
- **Undo:** for ten minutes after taking, Undo puts it all back.
- **Check:** count what is really there, correct any number that is wrong, and save. The page then shows who checked it last.

If a label won't scan, type its number in the search box with a #, such as `#14`.

Everything you put or take is recorded under your name. With a View Only account you see what is inside, without the buttons.

## Taking a device, and putting it back

Scan the shelf and select Take, or open the item and select Take.

- **For yourself:** choose what it is for, such as Daily work or Repair. It stays in the catalogue as “In use” and is on your **My items** page until you put it back.
- **For somebody else:** choose the person, or type a name if they have no account. Then say whether it is coming back. If it isn't, it leaves the lists, and only the people who manage the inventory still see it.
- **Put back:** every thing in use shows where it belongs. “Put back” returns it there. “Somewhere else” lets you choose or add another place, and bring back only some of several. You can also scan any shelf and select Put.
- **A colleague gave it to you?** Scan the label on the thing, or open its page, and select “I have it now”. If you give yours away, select “Give to somebody”.

“In use” at the top lists everything that is out. You see your own name there, and the names of people you gave something to. For everything else it says “Used by someone”, unless you have the permission “See who has what”.

<img src="images/in-use.png" alt="The In use page as an inventory manager sees it, with the names" width="900">

The picture shows the page of an inventory manager. Others see the same list with “Used by someone”.

## My items

**Taken, to put back** is what you still have. **My own things** are personal: a laptop or a tool that you bought yourself, for example. Select “Register something of mine”, or choose “Owned by: Me” when adding an item. Its label can say who it belongs to.

Personal things don't count as the company's stock. Only you or an inventory manager can take, change or delete them. Anybody signed in can see whose they are; the page behind a shelf's QR label doesn't show them without an account. What is already registered can't be claimed: ask an inventory manager to change the owner. Registering needs an account that may add items, so not View Only.

## Theme and font

Open the menu with your initials and choose “Theme and font”. Choices show straight away; save to keep them. The moon or sun at the top switches between light and dark. “High contrast”, “Atkinson Hyperlegible”, “OpenDyslexic” and the larger text sizes are there for easier reading.

## Your account

The same menu has “Change password”, “Two-step sign-in” and “Your devices”. If you lose a phone, remove it under “Your devices”, or ask an administrator to.

## Running the inventory

This part is for everyone except View Only accounts.

- **How it fits together:** a *category* (Firewalls) holds *models* (FortiGate 40F), and a model holds *pieces* (#1, #2). What is the same for all, such as the brand and the photo, belongs to the model and is entered once. Place, user and serial number belong to the piece. Pens and cables aren't followed piece by piece, only counted.
- **Add more of something you have:** open the model and select “Add more”, type how many, choose the place, save. That is all.

<img src="images/model.png" alt="The page of a model, with its pieces, who has them and the Add more button" width="900">

- **Add something new:** select “Add item”, choose the category by its picture, and type a name. Everything else can wait, unless your administrator requires it. Not in the list? “New category” makes one on the spot. The Location list ends with “+ New” for the same reason.
- **Serial numbers:** type or scan them while adding, one for each piece, or later with “Serial numbers” on the model's page. To see what is still open, filter the catalogue by Serial number, Missing.
- **Several of a kind that are only counted:** on the item's page, “Split into pieces” gives each its own number and place, and shows who has it. This is useful for devices that were entered as “5 pcs” before version 1.4.
- **Groups:** a group collects things from any category, for example “New branch kit”. Something can be in several groups, or in none. Tick items in the catalogue and select Groups to change many at once.
- **Reports:** tick items in the catalogue (your ticks stay while you search), then Report. Choose the details, look at the A4 preview, and print, save, share or email it. Tick “Site name, totals, who made it and when” if that should be on the first page. For a stock count, turn on the empty tick boxes and signature lines.

<img src="images/report.png" alt="Making a report: tick the details on the left, and see the A4 pages on the right" width="900">

- **Labels:** tick items and select Labels. Choose “Shelf strip” for narrow labels that are as long as their text.
- **Change a quantity:** on the item's page, use Take and Add. Taking a device asks who it is for. “Move to another location” keeps the total the same.
- **Sort new things:** the dashboard tells you when items put in by scanning are waiting. Edit each one, give it a proper name, category or model, and it leaves “Unsorted”.
- **Import from Excel:** Catalogue, Import. Save your sheet as “CSV UTF-8”, use the template's columns, and select “Check the file” first. If any row has a problem, nothing is imported. A row with a piece number or serial number is one piece; any other row is an amount. Files exported by version 1.3 still work.
- **Categories and locations:** open “Manage” at the top to add categories, groups, shelves and boxes, and to print labels.
- **Delete or archive:** archiving hides an item and can be undone. Deleting can't.
- **Export:** downloads whatever the catalogue is showing, with your filters.
