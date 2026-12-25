# Settings

[Wiki](../README.md) › Administration

This page goes through every setting in the browser: what it does, and when you would change it. A few things can't be changed here, because they are needed before the application starts. Those are in the [configuration file](../reference/configuration.md) on the server.

**You need** the permission “Change settings”. Open **Administration**, and then **Settings**.

Every change is in the [audit log](audit-log.md), and works at once. Nothing has to be restarted.

## Address

![The address on the Settings page](../../docs/images/manual-settings-address.png)

The address (**1**) is the name that people type, such as `inventory.example.com`. It is also in every QR label that you print. So decide on it **before you print labels**.

1. First let the name lead to the server, in the DNS of your network. [Address and certificate](../server/address-and-certificate.md) explains how.
2. Type the name here, without `https://`, and save.
3. You see “Settings saved. Now open https://inventory.example.com to check it. This address keeps working too.” Open it.

**Choose a name, not a number.** When the server moves to another number, you change one line in the DNS. With a number in the labels, you print all of them again.

**Your old address isn't lost.** The application adds it under **Other addresses that also work** (**2**), so that older labels keep working. The name from the installation always works too. You can't lock yourself out with a typing mistake.

| Message | Cause | What to do |
| --- | --- | --- |
| “Leave out the port. It is HTTPS_PORT in the file .env.” | You typed something like `inventory.example.com:8443` | Type only the name |
| “Use a name or an IPv4 address, such as 192.168.1.20.” | It has a character that can't be in an address, or it is an IPv6 address | Check for spaces and slashes |

## Name and look

| Setting | What it does |
| --- | --- |
| **Name shown at the top left** | Your organisation or branch. It is also in the authenticator app, where people see it beside their code |
| **Logo** | Beside the name, and on the sign-in page |
| **Colour theme, Light or dark, Font, Text size, Row spacing** | How the sign-in page looks, and all pages for people who haven't chosen for themselves |
| **Let people choose their own theme and font** | Leave this on. Some people need another font or a larger text to be able to read the pages |

## Catalogue

| Setting | Default | When to change it |
| --- | --- | --- |
| **Scanning a label shows what is there without signing in** | On | Turn it off if visitors shouldn't see the contents of a box. Everybody then has to sign in, also just to look. [What a stranger can see](../concepts/qr-labels.md#what-a-stranger-can-see) |
| **Show low-stock warnings** | On | Turn it off if nobody uses the warnings. Then **Buy**, **Refill** and **We don't have this** aren't shown under [Needs attention](../inventory/needs-attention.md). For a single model, use its own [settings](../inventory/model-settings.md#say-when-it-runs-low) instead |
| **Items per page** | 25 | From 10 to 200. A higher number makes pages slower on phones |
| **Reports can only be emailed to these domains** | Empty | Type `example.com`, and reports can't be sent to anybody outside. Empty allows every address |

## Signing in

| Setting | Default | When to change it |
| --- | --- | --- |
| **Let people stay signed in on their own phone for this many days** | 30 | Up to 90. With `0`, nobody can, and all remembered phones are signed out at once. People then type their password for each round along the shelves |
| **Sign people out after this many idle minutes** | 30 | From 5 to 480. Shorter is safer where computers are shared |
| **Require two-step sign-in for accounts with administrative access** | Off | Turn this on, after you have [set it up](../everyday/signing-in.md#turn-on-two-step-sign-in) for yourself. The others are asked to do so the next time they open a page |

**Administrative access** means any of these: managing users, managing roles, viewing the audit log, backups, or settings. So it includes Inventory Managers.

## Automatic backups

| Setting | Default | What it does |
| --- | --- | --- |
| **Back up automatically every day** | On | Turn it off only if something else makes backups, and you have tested a restore from that |
| **Hour to run** | 2 | From 0 to 23, in the time zone of the server |
| **Delete backups older than this many days** | 30 | |
| **Always keep at least this many backups** | 7 | Also when they are older. If the server was off for two months, your last backups are still there |

[Backups](backups.md) explains what is in them, and where they go.
