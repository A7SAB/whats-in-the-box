# Changes

## Next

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
