---
kind: index
tags: [index]
---

# Start here

What's in the Box is a self-hosted inventory for one place, such as an office, a lab or a workshop. It answers three questions: what do we have, how many, and where is it? These notes are the memory of the project: how it works, why it is built this way, and what is still open.

They describe version **1.6.1**, 24 December 2026. When a note and the code disagree, the code is right: correct the note.

## Read in this order

1. [Words on screen and in the code](project/Words%20on%20screen%20and%20in%20the%20code.md). A “model” on screen is `Product` in the code.
2. [Category, model, piece](topics/Category%2C%20model%2C%20piece.md), the idea that everything else rests on.
3. [Services and the Actor](system/Services%20and%20the%20Actor.md), the rule that every change follows.
4. [Containers](system/Containers.md), what runs where.
5. [Known issues](project/Known%20issues.md) and [Ideas that were not built](project/Ideas%20that%20were%20not%20built.md).
6. [History](history/History.md): what changed and which issues were solved.

## The rules that matter most

- [Rules live in services](decisions/Rules%20live%20in%20services.md). A view, a command or an import never writes to the tables itself.
- Every change that people make is in the [Audit log](topics/Audit%20log.md).
- [Label numbers never change](decisions/Label%20numbers%20never%20change.md). They are stuck on real shelves.
- [No outside services](decisions/No%20outside%20services.md). It works without internet once installed.
- [Only the name is required](decisions/Only%20the%20name%20is%20required.md). Think twice before asking people for more.
- [Nothing inline in the pages](decisions/Nothing%20inline%20in%20the%20pages.md), and pages work without JavaScript, on a phone, with the largest text.
- Nothing from a real installation belongs in the repository: use made-up names and `example.com`.

## The map

```mermaid
flowchart TD
  People[Browser, phone, command line, CSV] --> Views[Views and commands]
  Views --> Actor[Actor: who, from where, may they?]
  Actor --> Services[services.py: all the rules]
  Services --> Tables[(Tables)]
  Services --> Log[(Audit log)]
  Views --> Search[search.py: finding things]
  Search --> Tables
  Views --> Documents[PDF reports and labels]
  Views -. queues work .-> Scheduler[scheduler and mailer]
```

## All notes

**The inventory:** [Category, model, piece](topics/Category%2C%20model%2C%20piece.md) · [Settings of a model](topics/Settings%20of%20a%20model.md) · [Templates for new models](topics/Templates%20for%20new%20models.md) · [Needs attention](topics/Needs%20attention.md) · [Stock](topics/Stock.md) · [Locations](topics/Locations.md) · [QR labels and scanning](topics/QR%20labels%20and%20scanning.md) · [Who has what](topics/Who%20has%20what.md) · [Personal things](topics/Personal%20things.md) · [Groups and saved filters](topics/Groups%20and%20saved%20filters.md) · [Search](topics/Search.md) · [Packs](topics/Packs.md) · [CSV import and export](topics/CSV%20import%20and%20export.md) · [Photos and files](topics/Photos%20and%20files.md)

**People and safety:** [Roles and permissions](topics/Roles%20and%20permissions.md) · [Signing in](topics/Signing%20in.md) · [Two-step sign-in](topics/Two-step%20sign-in.md) · [Remembered phones](topics/Remembered%20phones.md) · [Audit log](topics/Audit%20log.md) · [Security in layers](topics/Security%20in%20layers.md)

**Output and looks:** [Reports and labels as PDF](topics/Reports%20and%20labels%20as%20PDF.md) · [Email](topics/Email.md) · [Themes and page layout](topics/Themes%20and%20page%20layout.md)

**Running it:** [Containers](system/Containers.md) · [Configuration](system/Configuration.md) · [Address and host names](system/Address%20and%20host%20names.md) · [Backups](system/Backups.md) · [Partial backups and restores](system/Partial%20backups%20and%20restores.md) · [Command line](system/Command%20line.md) · [Path of a request](system/Path%20of%20a%20request.md) · [Services and the Actor](system/Services%20and%20the%20Actor.md)

**Working on it:** [Set up for development](how-to/Set%20up%20for%20development.md) · [Tests](how-to/Tests.md) · [Checks on GitHub](how-to/Checks%20on%20GitHub.md) · [How to change things](how-to/How%20to%20change%20things.md) · [Make a release](how-to/Make%20a%20release.md) · [How to write history](how-to/How%20to%20write%20history.md) · [How to keep the wiki](how-to/How%20to%20keep%20the%20wiki.md)

**Decisions:** [Decisions](decisions/Decisions.md) · **Past and future:** [History](history/History.md) · [Version history](project/Version%20history.md) · [Known issues](project/Known%20issues.md) · [Ideas that were not built](project/Ideas%20that%20were%20not%20built.md) · [Upgrade from 1.3 to 1.4](project/Upgrade%20from%201.3%20to%201.4.md)

**From the code itself:** [Code index](code/Code%20index.md) lists every module and table. [Addresses](code/Addresses.md), [Capabilities](code/Capabilities.md), [Audit actions](code/Audit%20actions.md), [Templates](code/Templates.md), [Migrations](code/Migrations.md) and [Ready-made packs](code/Ready-made%20packs.md) are complete lists.

**The guides for people:** [README](../README.md) · [Wiki](../wiki/README.md) · [Architecture](../wiki/reference/architecture.md) · [Decisions behind the code](../docs/decisions.md) · [Security](../wiki/server/security.md) · [Backup and recovery](../wiki/server/recovery.md) · [Command line](../wiki/reference/command-line.md) · [Names instead of IP addresses](../wiki/server/address-and-certificate.md) · [Proxmox](../wiki/server/install.md) · [Packs](../wiki/reference/pack-format.md) · [Contributing](../CONTRIBUTING.md) · [Instructions for agents](../AGENTS.md) · [Changes](../CHANGELOG.md)

## Colors in the graph

In Obsidian, press Ctrl+G to open the graph. Each category has its own color:

| Category | Color |
| --- | --- |
| Start here | gold |
| The inventory: items, stock, places, labels | green |
| People and safety: roles, signing in, audit log | red |
| Output and looks: PDF, email, themes | pink |
| Running it: containers, backups, settings | orange |
| Working on it: how-to notes | lime |
| Decisions and their reasons | purple |
| Past and future: versions, known issues, ideas | magenta |
| History: changes and solved issues | beige |
| Code modules | blue |
| Database tables | turquoise |
| Test files | gray |
| Complete lists made from the code | light blue |
| Guides for people, outside this folder | brown |

The colors come from `memory/graph.json`. In a new copy of the vault, close Obsidian, copy that file to `.obsidian/graph.json` and open Obsidian again. This replaces the graph settings of that vault. A new note gets its color from the `tags` line at its top.

## Keep this up to date

- Every change to the project brings its notes along. [Instructions for agents](../AGENTS.md) has the steps.
- The notes in `memory/code` and the list in [History](history/History.md) are made by a script. After a change, run `python memory/refresh.py` in the folder of the repository.
- The other notes are written by hand. Change the note about a subject together with its code, and write down *why*. The code already says what.
- For a new session with Claude: `CLAUDE.md` makes Claude Code start here by itself. Elsewhere, “Read AGENTS.md first” is enough.
