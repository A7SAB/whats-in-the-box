# For agents that work on this repository

What's in the Box is a self-hosted inventory for one place. It answers three questions: what do we have, how many, and where is it? Your job is to keep it good at that.

The folder `memory` is the memory of the project: linked notes that also open as a graph in Obsidian. Read it before you work, and leave it up to date when you finish.

## Before you change anything

1. Read [Start here](memory/Start%20here.md) and [Known issues](memory/project/Known%20issues.md).
2. Look in [History](memory/history/History.md) for earlier work on the same subject.
3. Follow the links to the notes on your subject, and to the [Decisions](memory/decisions/Decisions.md) that touch it. Don't read all of the notes.

When a note and the code disagree, the code is right: correct the note.

## Stay on the subject

- Do what was asked. Write other problems that you find in Known issues instead of fixing them along the way.
- If a request goes against a decision or the purpose above, say so and ask before you build it.
- The rules for the code are in [Contributing](CONTRIBUTING.md) and [How to change things](memory/how-to/How%20to%20change%20things.md).

## In the same commit as your change

1. **History:** for a change that people or later agents should know about, and for every issue that you solved, add a note to `memory/history`. [How to write history](memory/how-to/How%20to%20write%20history.md) has the form. A typing mistake needs none.
2. **Issues:** add new ones to Known issues. Take solved ones out, because their story is now in the history.
3. **Notes:** correct the notes on the subject. A new decision gets its own note in `memory/decisions`, with the reason.
4. **Wiki:** if people see or do something differently, correct the page in `wiki`. [How to keep the wiki](memory/how-to/How%20to%20keep%20the%20wiki.md) says how.
5. **Indexes:** run `python memory/refresh.py`. It rewrites the notes about the code and the list of the history. Never edit those by hand.
6. **Check:** run `python memory/refresh.py --check`. GitHub runs it too. It fails when those notes are behind the code or a link leads nowhere.

## Never in the repository

Names of people, email addresses, details of a real server or inventory, passwords, and links to private chats or sessions. This is also true for commit messages and pull requests. Use made-up names and `example.com`.
