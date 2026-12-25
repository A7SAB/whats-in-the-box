# Scan a label

[Wiki](../README.md) › Everyday use

Scanning is the quickest way to use the inventory. You stand in front of a box, point your phone at it, and do what you came for: put, take or check.

If you have never done this, the tutorial [Your first scan](../start/first-scan.md) takes you through it step by step.

## Open the page of a box

1. Connect your phone to the network of your organisation.
2. Open the camera and point it at the QR code.
3. Select the link that appears.

![Left: box A-02 before signing in. Right: taking something from it](../../docs/images/manual-scan-and-take.png)

On the left you see the number and place of the box (**1**), what should be inside (**2**), and the three things that you can do (**3**).

**No camera at hand?** Type the number on the label in the search box, with a `#` in front of it: `#4`.

What you see depends on who you are:

| | Without signing in | Signed in |
| --- | --- | --- |
| Names, versions and quantities in the box | Yes | Yes |
| Conditions, such as “Used” | No | Yes |
| Piece numbers and serial numbers | No | Yes |
| **Put**, **Take**, **Check** | They ask you to sign in | Yes, unless your role is View Only |

## Put something in

1. Scan the box and select **Put**.
2. Choose what you put in:

![Left: the Put page. Right: the Check page](../../docs/images/manual-put-and-check.png)

- **What you had taken** is at the top (**1**). One tap returns it.
- **Something else** you find by typing its name (**2**).
- **More of what is already here** is at the bottom (**3**). Type how many and add them.

The page confirms it, for example “Put in FortiGate 60F #1.”

**What changes in the records** depends on [what kind of thing it is](../concepts/pieces-and-counts.md):

- **A piece** can only be in one place. So it leaves its old place by itself, and if somebody had it, that ends too.
- **Counted things** are added to the total. Putting in 5 cables means that you now own 5 more. If there are several colors or conditions, choose the right line.
- **Things that nobody counts** get a new label, such as **Exists**.

> [!WARNING]
> Are you carrying cables from one box to another? Don't use **Put**, because it would count them twice. Open the cable and select **Move to another location**.

### It isn't in the list

Select **Put in as new**, type a name, and add a photo if you can. You don't have to know the category.

The thing gets a provisional place in the group **Unsorted**, and the dashboard reminds the people who look after the inventory to [give it a proper name](../inventory/changing-and-removing.md#sort-new-things). It is better to put in something with a poor name than not to record it.

## Take something out

1. Scan the box and select **Take**.
2. **For things that are used up**, type how many and select **Take** beside them.
3. **For things that nobody counts**, take what you need. Then select how it is now, such as **Running low**.
4. **For things that come back**, tick them, say who they are for and what for, and select **Take what is ticked**.

![Left: taking things from a shelf, with things to use up, things to put back, and one that can't be taken. Right: a box with cable ties, which have labels instead of a number](../../docs/images/manual-take-kinds.png)

**Look at the word beside the name.** “PLA filament, Black” can be there twice: *Unused*, and *Used* (**1**). Take from the line that fits what is in your hand. Things that come back have a box to tick (**2**). What is broken is at the end, without a button (**3**). For things that nobody counts (**4**), select the label that is true afterwards.

[Take and return things](taking-and-putting-back.md) explains the choices.

**Did you make a mistake?** The page of the box shows **Undo what I just took** for ten minutes. It then says “Undone. It's back in here.” After that time you see “This can't be undone any more. Use Put instead.”, and you put the thing back in the normal way.

## Check what is really there

A check compares the box with the inventory. Do it when a number looks wrong, and for each box once in a while.

1. Scan the box and select **Check**.
2. Open the box and count.
3. Correct each number that differs (**4** in the picture above). A piece has a **1** if it should be there. Change it to **0** if it isn't. A thing with only a label has **Still here**: clear it if it is gone.
4. Is there something that isn't on the list? Select **put it in** at the top first, add it, and then start the check again.
5. Select **Save the check** (**5**), **also if everything was right**. The box then shows when it was last checked, and by whom.

| Message | Meaning |
| --- | --- |
| “Checked. Everything was right.” | No number was changed. The date of the check was |
| “Checked. 1 count corrected.” | The new number is saved, and the history says “Found while checking” |
| “Someone just changed Ethernet cable Cat6, 2 m. Count it again.” | A colleague took or put something while you were counting. **Nothing of your check was saved.** Look at the new numbers and count again |
| “The contents changed while you were counting. Check again.” | The same, for something that was added or removed |

## Scan a thing instead of a box

A label on the thing itself opens its own page. Without an account you see what it is, whether it is in use and where it belongs. Signed in, you see everything, and can take it or put it back.

This is useful for things that travel: you find a laptop in a meeting room, scan it, and know where it belongs.

## If scanning doesn't work

| What you see | Cause | What to do |
| --- | --- | --- |
| “This site can't be reached”, or a similar message of the browser | Your phone isn't on the right network | Turn on Wi-Fi or the VPN |
| A warning that the connection isn't private | Your phone doesn't know the certificate of the server yet | Ask your administrator. See [Address and certificate](../server/address-and-certificate.md) |
| The sign-in page | Looking needs an account, or the label is from an older version | Sign in |
| “This page doesn't exist” | The place was deleted, or the label belongs to another system | Look for the box by its name, and print a new label |
| “This place is archived, so nothing can go in or out.” | Somebody retired this box | Ask the person who looks after the inventory to restore it, or use another box |
| You see the contents, but no buttons | Your role is View Only | Ask an administrator for another role |

[A label won't scan](../problems/label-will-not-scan.md) has more about cameras and damaged labels.
