# How QR labels work

[Wiki](../README.md) › Understand the inventory

A label connects a real box to its page in the inventory. This page explains what is inside the QR code, what happens when somebody scans it, and what a stranger can see.

## What is in the code

The QR code holds a web address, and nothing else. The label on Box A-02 could contain this:

```
https://inventory.example.com/b/4-7KQ2MXPD9A
```

| Part | Meaning |
| --- | --- |
| `inventory.example.com` | The address of your server, from the settings at the moment of printing |
| `b` | A place. Things have an `i` |
| `4` | The number of the place. It never changes |
| `7KQ2MXPD9A` | A random code of ten characters. It is only on the label |

**The code doesn't contain the contents, the name or the location.** Those come from the inventory at the moment of scanning. That is why a label stays correct when you rename the box, move it, or put something else in it.

## What happens when you scan

```mermaid
flowchart TD
  S["A phone scans the label"] --> N{"Can the phone reach<br/>the server?"}
  N -- "No: mobile data,<br/>guest Wi-Fi" --> N1["The browser says that it<br/>can't find the page"]
  N -- "Yes" --> L{"Signed in?"}
  L -- "Yes" --> Y["The page of the box, with<br/>Put, Take and Check"]
  L -- "No" --> K{"Is the random code right, and<br/>is looking without an account<br/>turned on?"}
  K -- "Yes" --> P["The public page:<br/>names and quantities only"]
  K -- "No" --> I["The sign-in page"]
  P -- "Put, Take or Check" --> I
  I --> Y
```

If the place doesn't exist, somebody who is signed in sees “This page doesn't exist”. Somebody who isn't signed in only sees the sign-in page. The application never tells a stranger whether a number exists.

## What a stranger can see

By default, scanning a label shows something without an account. That is what makes labels handy for visitors and for colleagues who only want to look.

| Label on | Visible without an account | Never visible without an account |
| --- | --- | --- |
| **A box, shelf or room** | Its number, name and place. What is inside, with versions and quantities. For things that nobody counts, only the name | Conditions, piece numbers, serial numbers, notes, people, personal things, who checked it |
| **A thing** | Its name, brand, model number, category, where it belongs, whether it is in use | Who has it, who owns it, its serial number, notes and files |

This is what somebody without an account sees after scanning the label of the firewall, on the right:

![Left: the page My items of a colleague who is signed in. Right: the public page of a firewall, without a serial number or names](../../docs/images/manual-my-items-and-item-label.png)

### Why nobody can page through your shelves

The number of a place is easy to guess: after 4 comes 5. So the number alone opens nothing. A visitor also needs the ten random characters, and there are over a thousand million million combinations. The only way to know them is to have seen the label.

> [!WARNING]
> Treat a label like a list taped to the shelf. Whoever can photograph it **and** is on your network can read the list. Don't put photos of your labels on the internet.

If you want an account for looking as well, turn off **Scanning a label shows what is there without signing in** under **Settings**. The labels themselves stay the same.

## When does a label stop working?

| What you change | Does the label still work? |
| --- | --- |
| Rename or move the box | Yes. Only the printed text is old |
| Archive the box | Yes, for people who sign in. They see “This place is archived, so nothing can go in or out.” |
| Delete the box | No |
| Give the server another IP address | Yes, if your labels contain a name, and you change the name in your DNS |
| Change the address in the settings | Yes, as long as the old name still leads to the server |
| Restore an older backup | Yes, for places that existed then. A place that was added after the backup is gone |

The address is the weak spot. That is why you should set a name before you print, as described in [Address and certificate](../server/address-and-certificate.md).

## Labels from older versions

Labels of places from before version 1.3, and labels of things from before version 1.6.1, don't have the random code. They still work, but they ask everybody to sign in. Print them again if visitors should be able to use them.

## Related subjects

- [Print labels](../inventory/labels.md) has the steps and the sizes.
- [A label won't scan](../problems/label-will-not-scan.md) helps when it doesn't work.
