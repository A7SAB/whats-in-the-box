# A label won't scan

[Wiki](../README.md) › Troubleshooting

**In a hurry?** Type the number on the label in the search box, with a `#` in front of it, such as `#4`. That opens the same page.

Otherwise, first find out where it stops:

```mermaid
flowchart TD
  A["You point the camera<br/>at the label"] --> B{"Does a link<br/>appear?"}
  B -- "No" --> C["The <b>camera</b> can't<br/>read the code"]
  B -- "Yes" --> D{"Does a page of the<br/>inventory open?"}
  D -- "No" --> E["Your phone can't<br/><b>reach</b> the server"]
  D -- "Yes" --> F{"Is it the<br/>right page?"}
  F -- "No" --> G["Something about the<br/><b>place</b> or your account"]
  F -- "Yes" --> H["Everything works"]
```

## The camera can't read the code

- **Change the distance.** Start close, and move away slowly. Small codes on a shelf strip need about 15 cm, and large labels 30 cm or more.
- **Look for a reflection.** Tilt the phone a little, or switch off its light.
- **Clean** the label and the camera.
- **Try another label.** If that one works, this one is damaged, too small, or bent around an edge. [Print it again](../inventory/labels.md).
- **Try another phone.** If that one works, look in the settings of your camera for “QR codes”. Some older phones need an app for it.

**None of the new labels can be read?** They were probably printed too small. In the print window, choose 100 % or “Actual size”, not “Fit to page”.

## Your phone can't reach the server

The browser says “This site can't be reached”, or loads forever.

The label is fine. Your phone is in the wrong network: on mobile data, on the guest Wi-Fi, or outside without the VPN. [The site doesn't open](site-does-not-open.md#the-site-cant-be-found) has the steps.

## A page opens, but something is wrong

| What you see | Cause | What to do |
| --- | --- | --- |
| The sign-in page | Looking needs an account here. Or the label is from [before the random code](../concepts/qr-labels.md#labels-from-older-versions). Or its place was deleted: the application doesn't tell strangers which places exist | Sign in |
| “This page doesn't exist”, after signing in | The place or thing was deleted | Look for the contents by name. Take the label off the box, or add the box again and print a new label |
| “This place is archived, so nothing can go in or out.” | Somebody retired this box | Somebody who manages locations can restore it |
| The contents, but no **Put**, **Take** and **Check** | Your role is View Only | Ask an administrator for another role |
| Another name than on the label | The place was renamed after the label was printed | Nothing. It is the right place. Print a new label if it confuses people |
| Something else is in the box than on the page | Somebody forgot to record something | [Check the box](../everyday/scanning.md#check-what-is-really-there) |

## No label works any more

If all labels stopped working on the same day, the address in them doesn't lead to the server any more. You can see the address in the link that the camera shows.

**For administrators:** let this address lead to the server again.

- **It is a name,** such as `inventory.example.com`: correct the record in your DNS.
- **It is a number,** such as `192.168.1.20`: give the server this number back, if you can. Then [set a name](../administration/settings.md#address), and print new labels when you have time. The old ones work as long as the server has the old number.
