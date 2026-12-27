# Changes

## Next

- **Safer database and web server.** Old parts with known problems are gone from both. They are now built on your server, so the first update takes a few minutes longer.
- **Fixed:** a detail such as “Type” offered the types of every other item too. Now each item offers only its own. When you update, the lists that were mixed are divided: an item keeps what it uses, and what its template offers. You can also take a choice out of a list now.
- **Do things with several places at once.** Tick rooms, shelves or boxes, and move, print, archive or delete them together. Moving, archiving, adding and renaming have **Undo**. Printed labels keep working.
- **Locations are easier to read:** each place has only its own name, under what it is in. Open one to tick the items in it and move them somewhere else.
- **One page to add places.** It says what you will get, and where, before you add it. It takes the place of “Add location” and “Add numbered places”.
- **Fixed:** archiving or deleting a cabinet left its boxes behind, with the name of a cabinet that was gone. Now it asks what to do with them, and where the items should go.
- **Categories and templates are on one page.** Each category shows its own templates, with those for every category below. “Add template” and “Use” are right there.
- **Fixed:** templates for every category, such as “Filament” and “Tool”, seemed to do nothing, because “Add item” showed them only to who typed their name. They are now under “Start from a template”.
- **Lists by manufacturer.** Under Packs, type or paste what you buy from one manufacturer, choose a template for it if you like, and tick what you want. You can look at packs by manufacturer, and share only the things of one.
- **All ready-made packs have templates** for new things, and the items in a pack are sorted by category.
- **Adding something is much simpler.** Choose the category, type what it is, say where and how many. The page shows what is in your list already, so you see whether you add more or start something new. Who owns it is asked too, and serial numbers if the category requires them. The rest waits under “More options”.
- **Details at any time, as many as you like.** Some cables are 2m and others 12m? Select “Add a detail”, and say what the ones you have already are. Each length gets its own count, and you decide if it is always asked. “12m” works, also if Length was a number before.
- **The catalogue says what is different:** a line for each length or color, with its count and place.
- **Edit everything on one page:** the name, the details, and the place and quantity of each line.
- **Fixed:** a 12m cable added with the same name as a 2m one was counted with the 2m ones, and the 12m was lost. Now each has its own count.
- **Fixed:** a forgotten quantity or place left the page without adding anything. Now it says what is missing, and keeps what you typed.
- **The audit log has sections:** items and stock, taken and returned, places and lists, people and sign-in, system and reports, each with its number of entries. Entries stand under their day, and you can choose one person.
- **Fixed:** a room, a detail or a manufacturer with the name “items” broke the catalogue or the page Packs.
- **Fixed:** a backup or a pack that is damaged on the inside only said “Something went wrong”. Now it says what is wrong with the file.
- **Fixed:** the names of places broke in the middle of words, on the page of an item that is counted and in the catalogue on a small screen. A place that doesn't fit on one line now has a line for each part. The names under “Your devices” stay whole on a phone too.
- **Texts that are too long are no longer cut off.** Near a limit the page says how many characters are left. Too much is refused, with the length and the limit, and what you typed stays. This is the same for typing, importing and scanning, and a line break counts as one character everywhere.
- **Files that are too large are refused before they are sent.**
- **Fixed:** a very long word made some pages wider than the screen.
- **Fixed:** combining “Gripper finger, small” and “Gripper finger, large” suggested the name “Gripper finger,” with the comma.
- **Fixed:** after a group was deleted, the audit log only said “Something went wrong”.
- **Fixed:** “Remove” takes a location or a detail off the form at once. It was a tick box that left the row standing there. If something was saved in that row, a line with “Undo” stays until you save.
- **Fixed:** printing labels for ticked places could show the labels of last time when nothing was ticked. Now it says that you should tick the places first.
- **Buttons ask for what they need.** If you forgot to tick or fill in something, the page stays as it is, says so beside the button, and marks where to tick.
- **Models you can shape yourself.** Give a model your own attributes, and versions such as colors or sizes, each with its own count. Add your own condition labels, such as “New” or “To be repaired”. Follow a thing by count, piece by piece, or with only a label: there, running low, none.
- **Better low alerts:** for everything, for each version or for one place. It says “Refill” when there is more somewhere else, and “Buy” when there isn't. Or switch the alert off.
- **Templates** fill in all of this for a new model. Six are ready-made, you can keep the settings of an item as one, and you can change, clone and lock them under Administration, Categories and templates. Changing a template never changes what was made with it.
- **Needs attention** collects what ran out, runs low, expires, is broken or wasn't checked, with a shopping list.
- **The catalogue shows only what you really have or had.** Models that nothing was ever added to are under the filter “Never added”.
- Also new: batches with an expiry date, combining similar models into one, counted things that come back, packs with versions, and new columns in the CSV file.

When you update, models that never had anything in them become templates. Everything else stays, with its numbers, places and printed labels. The new permission “Manage templates” is for administrators and inventory managers. `scripts/update.sh` makes a backup first, as always.

- **Restore a full backup in the browser.** Under Administration, Backups, administrators can now upload a full backup (`.tar`) too, also from an older version. It is checked first, the present state is saved, and if anything goes wrong everything is put back. Afterwards everybody signs in again, with the accounts from the backup.

## 1.6.1

- **Anyone who scans an item's label sees what it is** and where it belongs, without signing in. It never says who has it or who owns it. Doing anything needs an account. The setting for shelf labels covers these too.

- **Fixed:** opening a preview with several pages could stop the web server for a moment.

Item labels printed earlier still work, but ask for a sign-in first, because they don't have the secret part. Print them again to let everybody read them. Shelf and box labels stay as they are.

## 1.6.0

- **Taking things says who has them.** For yourself, with a reason in one tap, or for somebody else. Things that aren't coming back leave the lists and are under “Given out”. Pens and cables are still only counted down.
- **My items:** what you have to put back, and your own things.
- **Owned by:** people can register their own things. They don't count as stock, and the label can name the owner. Only managers can change an owner.
- **Names are private.** Without the new permission “See who has what”, it says “Used by someone”.
- **Putting back** shows where a thing belongs, and can go to another or a new place, or be a part of several.
- Also new: Undo, taking several things at once, “I have it now”, a report on who has what, “3 available, 2 in use” in the catalogue, and what somebody still has on their account page.
- **Fixed:** putting something in by scanning, while it was still on loan, counted it twice.

After updating, check under Categories that things people bring back are followed *piece by piece*, because things that are only counted are treated as used up. Your loans carry over. Inventory managers see the names; give the permission to others under Users if they need it.

## 1.5.0

- **Packs:** eight ready-made lists for different kinds of places, your own packs and logos, and a way to share your lists. A skill for Claude helps to make and correct them.
- **241 icons** for categories, sorted by subject.
- **Locations have three levels:** a room, a cabinet, rack or shelf in it, and a box, drawer or shelf in that. Renaming a room or cabinet moves its contents along.
- **Shelf strips:** labels of one height that are as long as their text.
- **The address is a setting.** It can be changed in the browser, without a restart, and the old one keeps working.
- **Reports** no longer have the logo. The line with the site's name, totals, maker and time is a choice.
- **Lists line up:** numbers, counts and buttons are in columns under Locations, Groups and other lists.
- **Calmer colours:** each theme is one colour with its own tints.

Updating is as usual. Nothing in your inventory changes, and CSV files and backups from earlier versions still work.

## 1.4.0

- Models with numbered pieces, groups across categories, combined and saved filters. Only the name is required.

## 1.3.0

- Printed reports with a preview and email, lending, partial backups, QR labels that open without an account, own logo.
