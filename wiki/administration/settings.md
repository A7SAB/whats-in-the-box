# Settings

[Wiki](../README.md) › Administration

**Who can do this:** accounts with the permission “Change settings”. Open **Administration**, **Settings**.

## Address

The name that people type, and that is printed in every QR label. Set it **before you print labels**.

1. Let the name point to the server first, in your DNS or router. [Names instead of IP addresses](../../docs/network.md) explains how.
2. Type it under **Address**, without `https://`, and save.
3. Open the new address to check it.

Use a name, not a number such as `192.168.1.20`. When the server gets another number, you then only change your DNS, and the labels keep working.

The old address stays under “Other addresses that also work”, so older labels keep working for as long as that name points to the server. The address from the installation always works, so you can't lock yourself out.

## Everything else

| Setting | What it does |
| --- | --- |
| Name at the top left, and logo | Also on the sign-in page |
| Theme, font, text size, row spacing | The look on the sign-in page, and for people who haven't chosen their own |
| Let people choose their own theme and font | Turn off to give everyone the same look |
| Scanning a label shows what is there without signing in | Turn off to require an account for looking too |
| Show low-stock warnings | Turns all warnings about running low on or off |
| Items per page | In the catalogue, from 10 to 200 |
| Reports can only be emailed to these domains | For example `example.com`. Empty allows every address |
| Stay signed in on their own phone | The number of days, up to 90. 0 turns it off and ends all of them |
| Sign people out after idle minutes | From 5 to 480. A remembered phone can still put, take and check after that |
| Require two-step sign-in | For accounts with administrative access |
| Backups | On or off, the hour, how many days to keep them, and how many to keep at least |

Every change is in the [audit log](audit-log.md).

## Sending email

People can always save a report and attach it to an email themselves. To let the server send reports, somebody with access to it does this once:

1. Fill in the lines that start with `MAIL_` in `.env`.
2. Put the password in `secrets/mail_password`.
3. Run `./scripts/setup.sh`, then `docker compose up -d`.

An email that can't be delivered is tried again for about five hours. Each person can send up to 20 an hour.
