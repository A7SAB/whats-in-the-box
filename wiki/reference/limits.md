# Limits

[Wiki](../README.md) › Reference

All sizes, numbers and times in one place. “Settings” means that an administrator can change it in the browser, and “`.env`” that it is in the [configuration file](configuration.md). The others are fixed.

**How characters are counted:** a letter, a space, a line break and most emoji each count as one. Spaces at the start and the end don't count. Near a limit the page says how many are left. A text that is too long is refused, with its length and the limit. It is never cut off.

## Items and stock

| What | Limit |
| --- | --- |
| Quantity in one place | 1,000,000,000 |
| Pieces that you can add or split at once | 200 |
| Name of a model | 2 to 160 characters |
| Name of a batch | 80 characters |
| Brand, model number, part number, serial number | 120 characters |
| Description, notes | 4,000 characters |
| Unit | 20 characters |
| Time to undo a take | 10 minutes |
| Things without a date count as late after | 30 days |

## Models and their settings

| What | Limit |
| --- | --- |
| Attributes of a model | 40 |
| Versions of a model | 300 |
| Condition labels of a model | 20 |
| Choices of an attribute | 200, each up to 60 characters |
| Name of an attribute or condition label | 40 characters |
| Answer to an attribute | 200 characters |
| Name of a template | 160 characters |
| Days for warnings and checks | 0 to 3,650 |
| Different answers of an attribute in the filter of the catalogue | 100. With more, use the search |

## Places, categories and groups

| What | Limit |
| --- | --- |
| Levels of a location | 3 |
| Name of a room, cabinet or box | 80 characters |
| Places that you can add at once | 60 |
| Name of a category or group | 80 characters |
| Name of an extra detail | 40 characters |

## Files

| What | Limit | Change it |
| --- | --- | --- |
| Size of a photo or file | 10 MB | `.env`, up to 25 |
| Files for each item | 12 | |
| Size of an image | 40 million pixels. It is stored with at most 2,000 pixels on its longest side | |
| Kinds of files | JPEG, PNG, WebP, PDF | |

A file that is too large is refused before it is sent.

## Import, reports, labels and email

| What | Limit |
| --- | --- |
| Rows and size of an import | 20,000 rows, 5 MB |
| Problems shown after a check | 50 |
| Items in a report | 1,000, and 200 photos |
| Labels in one print | 500 |
| Copies of each label | 20 |
| Size of a label | 45 × 22 mm to 194 × 281 mm |
| Height of a shelf strip | 14 to 40 mm, or from 8 mm without a code |
| Recipients of one email | 10 |
| Emails for each person | 20 in an hour |
| Attempts to deliver an email | 6, in about five and a half hours |
| Saved filters for each person | 30 |

## Signing in

| What | Limit | Change it |
| --- | --- | --- |
| Length of a password | At least 12 characters | |
| Wrong attempts, before a wait of 15 minutes | 5 for one account from one device, 25 from one device, 25 for one account | |
| Signed out without activity | 30 minutes | Settings, 5 to 480 |
| Signed out in any case | 12 hours | `.env` |
| A phone stays signed in | 30 days | Settings, 0 to 90 |
| Remembered devices for each person | 10 | |
| Time for the code after the password | 5 minutes | |

## Backups

| What | Limit | Change it |
| --- | --- | --- |
| Automatic backups are kept | 30 days, and at least 7 | Settings |
| A failed backup is tried again | After 30 minutes | |
| Largest file to restore in the browser | 1 GB. Use the command line for more | |
| Content of an inventory backup, unpacked | 4 GB | |
| Passphrase | At least 12 characters | |
| Time to upload a file | 10 minutes | |
| An uploaded file that nobody confirmed is deleted | After 6 hours | |

## Packs

| What | Limit |
| --- | --- |
| Categories, groups | 300 each |
| Locations | 1,000 |
| Models | 2,000 |
| Logos | 300, each up to 5 MB, and up to 25 MB in one go |
| Size of a pack | 2 MB for the list, 20 MB with logos |

## Server

| What | Limit | Change it |
| --- | --- | --- |
| Memory | 1 GB for the database, 768 MB for each part of the application, 256 MB for the proxy | `docker-compose.override.yml` |
| Requests at the same time | 8 (2 processes with 4 threads) | `.env`, `WEB_WORKERS` |
| Log files | 50 MB for each container | `docker-compose.override.yml` |
