# Security architecture

[Wiki](../README.md) › Reference

What the application protects, against whom, and how. This page is for people who decide whether the inventory may run in their network, and for developers. For the things that **you** have to do, see [Secure the server](../server/security.md).

## What is worth protecting?

| What | What could go wrong |
| --- | --- |
| **The truth of the inventory** | Somebody changes a number or deletes an entry, and nobody notices |
| **Who has what** | Colleagues read what is none of their business |
| **What you own, and where it is** | A thief gets a shopping list |
| **Accounts** | Somebody signs in as somebody else |
| **The server** | It is used to attack others |

## Layers

No single measure is perfect. So somebody who gets past one still stands in front of the next:

```mermaid
flowchart TD
  A["A device"] --> L1["<b>1. Network</b><br/>Only allowed networks get an answer"]
  L1 --> L2["<b>2. Encryption</b><br/>HTTPS only"]
  L2 --> L3["<b>3. Signing in</b><br/>Password, limited attempts,<br/>optional second step"]
  L3 --> L4["<b>4. Permissions</b><br/>Checked twice for each action"]
  L4 --> L5["<b>5. Rules of the data</b><br/>In the services and in the database"]
  L5 --> L6["<b>6. Closed containers</b><br/>No administrator rights, no internet"]
  L6 --> L7["<b>7. Audit log and backups</b><br/>To notice it, and to repair it"]
```

## Signing in

- **Passwords** need 12 characters. Known passwords from a list, only digits, and ones that are mostly the username are refused. They are stored as Argon2id hashes, which can't be turned back.
- **Guessing** is limited: 5 attempts for an account from one address, 25 from one address, and 25 for one account. After that comes a wait of 15 minutes. The answer is the same for an unknown name and a wrong password.
- **Two-step sign-in** uses codes that change every 30 seconds (TOTP). Each code works once. The key is stored encrypted, and the recovery codes only as fingerprints.
- **Sessions** end after 30 minutes without activity, and after 12 hours in any case. The cookies can't be read by scripts, and are sent only over HTTPS.
- **There is no default account.** So there is no password to forget to change.

## A phone that stays signed in

The cookie on the phone changes **each time it is used**. If somebody copies it, sooner or later the old one comes back. The application then knows that it exists twice, ends it, and writes “Blocked a copied sign-in cookie” in the log.

Without the password, such a phone can only do [everyday things](../concepts/permissions.md#a-phone-that-stays-signed-in).

## Permissions

Each action is checked twice on the server: when the page is opened, and again in the service that changes the data. A forgotten check in one place doesn't open a hole. An automatic test tries each address of the application with each role.

Nobody can give away more than they have, or take over an account that has more. [Accounts, roles and permissions](../concepts/permissions.md#rules-that-protect-the-system) has these rules.

## Risks, and what is done about them

| Risk | What the application does | What remains |
| --- | --- | --- |
| Somebody guesses passwords | Limited attempts, long passwords, optional second step | A password that was told to somebody. Require two-step sign-in |
| A stolen or lost phone | Few rights without the password. Can be removed from any other device | What an everyday user can do, until somebody removes it |
| Somebody scans a label without an account | Only names and quantities, behind a random code. Can be turned off | Whoever sees the label and is in your network can read it |
| Colleagues look up who has what | Names need a permission, on every page and in every report | People who may read the audit log see them too |
| Somebody makes themselves an administrator | Nobody can change their own role, or give more than they have | |
| Somebody claims a laptop as their own | Only managers can change an owner | Watch for new personal things in the audit log |
| Commands hidden in a text field (SQL injection) | The database gets texts and commands separately | |
| Scripts hidden in a text field (XSS) | All text is shown as text. The browser is told to run no scripts except those of the application | |
| Another website sends a form in your name (CSRF) | Each form has a secret mark | |
| Dangerous files | Recognised by their content. Pictures are drawn again, which also removes the place where a photo was taken. Stored under random names | A harmful PDF. It opens without access to the application |
| A manipulated pack | Read as data only, checked against a strict list. SVG isn't accepted | |
| Formulas in an export | Defused with an apostrophe | |
| A forged address | Only names from the settings get an answer | |
| Somebody changes the audit log | The database refuses it | Somebody with full control of the server can go around it. Keep backups elsewhere if that matters |
| Somebody breaks in through the application | The containers have no administrator rights, can't change their own files, and have no way to the internet | |
| Known holes in libraries | Fixed versions with checksums, and a check each week on GitHub | You have to install updates |
| Reports leave the organisation | A permission of its own, a list of allowed domains, 20 emails an hour, all in the log | Somebody can still print, or take a photo of the screen |
| A stolen backup | The configuration is always encrypted. The secret keys aren't in any other backup | **Full backups and inventory backups aren't encrypted.** Protect the place where they are |
| A damaged or forged backup | Checksums for each part, and your password before anything changes. An inventory may only hold what is on a strict list. A full backup can only be uploaded by an administrator, and can't start programs on the server | A full backup replaces everything in the database, also the accounts and the audit log. Upload only files that you trust |
| The server is lost, or somebody encrypts it | A backup each night, tested after it is written | Only helps if it is on another disk, and one copy isn't connected |
| Two people change the same thing | The second one is told | |

## What leaves the server

**Nothing, by itself.** The application doesn't look for updates, sends no statistics, and loads nothing from other servers. There are two exceptions that you start: reports by email, if you set it up, and the downloads during an installation or update.

## What it doesn't protect against

It is better to know these than to assume the opposite:

- **An administrator of the server.** Whoever can open the files on the server can read everything, and can change it.
- **The open internet.** The application is made for an internal network. It has no protection against floods of requests.
- **Looking isn't logged.** The audit log shows changes, not who opened a page.
- **A person who takes something without recording it.** That is what [checking a box](../everyday/scanning.md#check-what-is-really-there) is for.

## Report a weakness

Please report it privately, as described in [Security](../../SECURITY.md), and not in a public issue. Then there is time to correct it before others know about it.
