# What happens when stock moves

[Wiki](../README.md) › Understand the inventory

There are five ways in which something can leave its place, and one in which it stays and still changes. They look alike on a shelf, but the inventory records each of them differently. This page follows them one by one, so that you can choose the right button and explain the numbers afterwards.

## Which one is it?

| What really happens | What you select | Total | Is somebody expected to bring it back? |
| --- | --- | --- | --- |
| It goes to another place | **Move to another location** | Stays the same | No. It isn't gone |
| It is used up, like a cable | **Take**, for counted things | Goes down | No |
| It is still there, but opened or broken | A [condition label](versions-and-conditions.md#condition-labels-how-something-is-now) | Stays the same | No. It isn't gone |
| Somebody uses it and returns it | **Take**, for pieces | Goes down, and “in use” goes up | Yes |
| Somebody keeps it for good | **Take**, for somebody else, and it isn't coming back | Goes down | No |
| It is lost or broken | **Close**, by a manager | Doesn't change again | No |

## The life of a piece

A piece such as FortiGate 60F #1 is always in exactly one of these states:

```mermaid
stateDiagram-v2
  [*] --> Available: Add item
  Available --> Available: Move
  Available --> InUse: Take
  InUse --> Available: Put back
  InUse --> InUse: Give to somebody
  Available --> GivenOut: Take, and it isn't coming back
  GivenOut --> Available: Put back after all
  InUse --> Archived: Close
  GivenOut --> Archived: Close
  Available --> Archived: Archive
  Archived --> Available: Restore
  InUse: In use
  GivenOut: Given out
```

- **Available:** it is in its place. Anybody with the permission can take it.
- **In use:** somebody has it, and it comes back. It stays in the catalogue.
- **Given out:** somebody keeps it. It leaves the catalogue and the totals.
- **Archived:** it isn't used any more. It is hidden, and its history stays.

Two of these can't happen at once. A piece can't be in Box A-02 and also with Sara. The database makes sure of that, even if two people select **Take** in the same second: the first one gets it, and the second one sees a message.

## Moving to another place

Omar carries 5 cables from Box A-02 to Box A-01, and records it with **Move to another location**.

| Place | Before | After |
| --- | ---: | ---: |
| Box A-01 | 3 | 8 |
| Box A-02 | 20 | 15 |
| Box B-03 | 12 | 12 |
| **Total** | **35** | **35** |

Both changes are saved together. There is no moment at which the cables are in neither box, or in both.

For a **piece**, there is a shorter way. Put it in the new box, scan that box, select **Put**, and choose the piece. The inventory concludes that it must have left its old place, and corrects that by itself. It also ends the entry if somebody had it.

> [!WARNING]
> That shortcut works for pieces only. If you scan a box and **Put** 5 cables in it, the inventory **adds** 5. It can't know that they came from another box. For counted things, use **Move to another location**.

## Using something up

Taking 2 cables from Box A-02 lowers the stock record from 20 to 18. Nobody is asked who or why. The audit log does record who did it, but the page of the cable doesn't show that to colleagues.

**Counted things can also come back.** For tools of which nobody asks *which one*, somebody can choose **It comes back, such as a hammer** in the [settings of the model](../inventory/model-settings.md#coming-back-expiry-dates-and-checks). Taking one then works as in the next part, only without a number.

**Things with only a label** have no number to lower. Whoever takes some says how it is now, such as **Running low**.

## Changing the condition

Two of three unused spools are opened, and stay on the shelf. Nothing left, so nobody should use **Take**. Omar says that 2 changed to **Used**:

| Record | Before | After |
| --- | ---: | ---: |
| PLA filament, Black, Unused | 3 | 1 |
| PLA filament, Black, Used | 1 | 3 |
| **Total** | **4** | **4** |

The low alert may still appear, because opened spools [don't count for it](versions-and-conditions.md#condition-labels-how-something-is-now) here.

## Borrowing and returning

When you take a piece, two things happen at once:

```mermaid
sequenceDiagram
  actor Sara
  participant App as Inventory
  participant Rec as Stock record of Box A-02
  participant Entry as Entry “in use”
  Sara->>App: Take FortiGate 60F #1, for Repair
  App->>App: May Sara do this? Is it really there?
  App->>Rec: 1 becomes 0
  App->>Entry: New: Sara has it, it belongs in Box A-02
  App-->>Sara: “Took FortiGate 60F #1.”
  Note over Sara,Entry: Three days later
  Sara->>App: Put back
  App->>Entry: Ended: returned today
  App->>Rec: 0 becomes 1
  App-->>Sara: “Put back in … Box A-02.”
```

The entry knows who has it, what for, since when, and where it belongs. It is never deleted. When Sara returns the firewall, the entry ends and becomes history.

**A part can come back.** Maya borrowed 10 cables and returns 7. The entry is split: 7 are returned and back in stock, and 3 stay with Maya.

**It can go on to somebody else.** Sara hands the firewall to Omar at his desk. She selects **Give to somebody**, or Omar scans the firewall and selects **I have it now**. Her entry ends and his begins. The stock record isn't touched, because the firewall never went back to the box.

**When is it late?** An entry with a date is late the day after that date. An entry without a date is late after 30 days. Late things appear on the dashboard, under **Time to ask for these back**. The application sends no reminders by email.

## Giving something away

If you choose **Somebody else** and say that it isn't coming back, the thing is *given out*. It leaves the catalogue and isn't counted any more. People who may see who has what still find it under **Given out**, and can put it back if it returns after all.

## Correcting a number

Sometimes the shelf and the inventory disagree. Somebody forgot to record something, or counted wrong. Don't correct this with **Take** or **Add**. Scan the box and select **Check**: you type what you really see. The history then says “Found while checking”, which is the truth, and the box shows when it was last checked.

## Example: when there isn't enough

This is the most common refusal, so it is worth seeing once in full.

**What Sara does:** she needs 5 cables, scans Box A-01, types `5` and selects **Take**. According to the inventory, the box has 3.

**Why it can't be done:** a stock record never goes below zero. The application checks this at the moment of taking, and the database checks it again.

**What she sees:**

![Left: a confirmation after taking two cables, with the button to undo it. Right: the message that there are only 3, so 5 can't be taken](../../docs/images/manual-taken-and-too-few.png)

On the left, a take that worked (**1**), with the way back (**2**). On the right, the refusal: “There are only 3 at Equipment room, Cabinet A, Box A-01, so you can't take 5.” (**3**)

**What changed:** nothing. The box still has 3, and there is no entry in the history. The application doesn't take the 3 that are there.

**What she can do:**

1. **Take 3 here and 2 elsewhere.** The page of the cable shows that Box A-02 has 20.
2. **Count, if she sees 5 with her own eyes.** Select **Check**, type `5`, and save. Then take them.
3. **Add them, if a delivery wasn't recorded.** Select **Put**, and add what arrived.

[The number is wrong, or something is missing](../problems/stock-is-wrong.md) goes through the other situations.

## Two people at the same time

| Situation | What the second person sees | Result |
| --- | --- | --- |
| Both take the last cable | “There are only 0 at …, so you can't take 1.” | One cable is taken, not two |
| Omar counts a box while Sara takes something from it | “Someone just changed Ethernet cable Cat6, 2 m. Count it again.” | Sara's take stays. Omar's whole check isn't saved |
| Both edit the same item | “Someone else changed this item while you were editing it. Open it again to see their changes, then redo yours.” | The first change stays. Nothing is overwritten in silence |

## Related subjects

- [Take and return things](../everyday/taking-and-putting-back.md) has the steps.
- [Change quantities and move stock](../inventory/quantities-and-moving.md) is for the people who keep the numbers right.
- [Audit log](../administration/audit-log.md) shows every one of these changes, with the numbers before and after.
