# Print labels

[Wiki](../README.md) › Manage the inventory

A label turns a box into a page that everybody can open with a phone. This page shows how to print labels on normal paper or on sheets of stickers. [How QR labels work](../concepts/qr-labels.md) explains what is in the code.

**You need** the permission “Print labels”. All roles have it, except View Only. For places, you also need “Manage locations” to open the list of locations.

> [!WARNING]
> **Check the address before you print the first label.** It is at the top of the Labels page, and it is in every code. If it is a number such as `192.168.1.20`, ask an administrator to [set a name](../administration/settings.md#address) first. With a number, all of your labels stop working on the day that the server gets another number.

## Print labels

1. Choose what you want labels for:
    - **Places:** open **Locations**, tick them, and select **Labels for ticked**. **Print all labels** takes every place.
    - **Things:** tick them in the catalogue, and select **Labels**.
    - **One thing:** open it, and select **Label**.
2. Choose the shape and the size, and select **Update the preview**.
3. Select **Open to print**.
4. In the print window of your browser, choose **A4** and **100 %** or **Actual size**. With “Fit to page”, the labels become smaller and don't match a sheet of stickers.
5. Scan one label from the paper before you print a hundred.

![The Labels page with its choices on the left, and the preview of the A4 page on the right](../../docs/images/manual-labels.png)

- **1** The address in the codes.
- **2** All the same size, or strips.
- **3** The size.
- **4** What is written beside the code.
- **5** Opens the pages for printing.

## Choose a shape and a size

| Shape | Good for | Size |
| --- | --- | --- |
| **Every label the same size** | Boxes, drawers, devices, and sheets of stickers | From 45 × 22 mm to 194 × 281 mm |
| **Shelf strip, as long as its text needs** | The narrow front edge of a shelf | You choose the height: from 14 mm with a QR code, or from 8 mm without one |

The buttons fill in usual sizes, such as Drawer, Box and Large box.

**How large should it be?** A phone reads a code from about ten times its width. A code of 2 cm works at 20 cm, which is right for a drawer. For a box on the top shelf, print a larger one.

**On a sheet of stickers:** measure one sticker, and type its width and height. If the first sheet is partly used, say how many are gone under **Labels already used on the first sheet**. Turn off **Cutting lines**.

## Choose what is printed

The name is always on the label. You can add the number of the box, the serial number, brand and model, room or location, owner, batch and expiry date, condition, category, and the name of your site. The version, such as the color, is always there, because it is a part of the name.

- **For boxes,** keep the number. Somebody without a camera can then search for `#4`.
- **For devices,** the serial number helps when you call the manufacturer.
- **Leave the condition off.** The label stays on the thing when the condition changes.
- **For chemicals and medicine,** keep the batch and the expiry date. People then see it without a phone.
- **Think twice about the owner.** The public page never shows a name, but the paper does.

## Where to put labels

- On the front, where you see it without moving the box.
- On the box, not on its lid. Lids get swapped.
- Flat. A code around a corner or on a cable can't be read.
- Under clear tape in a workshop. Choose matt tape, because a reflection hides the code.

## When do you need a new one?

| What happened | New label? |
| --- | --- |
| The box has another cabinet or name | Not for scanning. Only the printed text is old |
| The contents changed | No. The contents aren't on the label |
| The address of the site changed | Not as long as the old name leads to the server |
| It is from before version 1.3 (places) or 1.6.1 (things) | Only if people without an account should be able to use it |
| It is torn or faded | Yes. The new one is the same |

## Messages

| Message | Cause | What to do |
| --- | --- | --- |
| “Which places? Tick the ones you want labels for, or use “Print all labels” at the top.” | You selected **Labels for ticked**, and nothing was ticked | Tick the places. The boxes are marked in red |
| “Tick the items or places you want labels for first.” | Nothing was ticked | Go back and tick something |
| A message below the width or height, such as “Ensure this value is greater than or equal to 45.” | The label is too small for a code that can be read | Use the smallest size that is allowed, or a strip |

One print can have 500 labels, and up to 20 copies of each.

If a label doesn't open the right page, see [A label won't scan](../problems/label-will-not-scan.md).
