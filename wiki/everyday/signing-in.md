# Sign in

[Wiki](../README.md) › Everyday use

You need an account to change anything, because the inventory records who did what. This page covers the first sign-in, a phone that stays signed in, and a second step that protects your account.

You don't need an account to look inside a box by [scanning its label](scanning.md), unless your administrator turned that off.

## Sign in for the first time

Your administrator gives you three things: an address such as `https://inventory.example.com`, a username, and a temporary password.

1. Connect to the network of your organisation, and open the address in a browser.
2. Type your username and the temporary password, and select **Sign in**. If your account has an email address, you can type that instead of the username.
3. The page says “Your password is temporary. Choose your own to continue.” Type the temporary password once more, and then your new password twice.
4. Save. The dashboard opens.

### What makes a good password

It needs at least 12 characters. Four unrelated words, such as *copper ladder moon nine*, are long, hard to guess and easy to remember.

| You try | The application says | Why |
| --- | --- | --- |
| `summer24` | “This password is too short. It must contain at least 12 characters.” | Short passwords can be guessed by trying them all |
| `sarahaddad2026`, as the user `sarahaddad` | “The password is mostly your username. Choose something else.” | Your username is the first thing people try |
| Only digits | It is refused | The number of possibilities is too small |

Your old password stays valid until a new one is accepted.

## Stay signed in on your own phone

If you scan often, you don't want to type a password each time. When you sign in on **your own** phone, tick **Keep me signed in on this phone or computer**.

Scanning then opens the box straight away, normally for 30 days. After that you sign in once more. On such a phone you can search, put, take and check. If your account allows it, you can also add items, change quantities and print labels.

For anything with greater consequences, such as deleting something or exporting the list, the application shows “Confirm it's you” and asks for your password. So a lost phone can't do the most harm.

> [!WARNING]
> Don't tick it on a computer that others use too. Everything they do would be recorded under your name.

**You don't see this choice?** Your administrator has turned it off.

**You lost the phone?** On another device, open the menu with your initials at the top right, select **Your devices**, and remove the phone. It is signed out at once. An administrator can do this for you as well.

You can have up to 10 such devices. When you add another, the one that you haven't used for the longest time is removed.

## When you are signed out

Without a remembered phone, a session ends:

- after 30 minutes without activity. Your administrator can set this to between 5 minutes and 8 hours
- after 12 hours, even if you were busy the whole time
- when somebody changes your password, or deactivates your account

After you sign in again, you return to the page you wanted. What you had typed in a form but not saved is lost.

## Turn on two-step sign-in

With two-step sign-in, a password alone isn't enough. You also type a six-digit code from an app on your phone. Somebody who has seen your password then still can't get in.

1. Install an authenticator app on your phone. Any app that shows six-digit codes works.
2. In the inventory, open the menu with your initials and select **Two-step sign-in**.
3. Scan the picture with the authenticator app. It starts to show codes.
4. Type the current code, and select **Turn on**.
5. **Print the recovery codes, or write them down.** Each one replaces the phone once.

> [!CAUTION]
> The recovery codes are shown only this one time. If you lose your phone and have no codes, you can't sign in by yourself any more, and an administrator has to turn off two-step sign-in for you. Don't keep the codes on the same phone.

**“That code doesn't match. Check that the clock on your phone is right.”** The codes depend on the time and change every 30 seconds. Set the clock of your phone to automatic, wait for a new code, and try again. Nothing is turned on until a code matches.

Your administrator may require this for accounts with administrative access. You then see “Accounts with administrative access must set this up before continuing.”, and can't go on without it.

## The menu with your initials

| Choice | What it is for |
| --- | --- |
| **Theme and font** | [How the pages look to you](theme-and-font.md) |
| **Change password** | You need your current one. Your other sessions and remembered devices are signed out |
| **Two-step sign-in** | Turn it on or off |
| **Your devices** | The phones and computers on which you stay signed in |
| **Sign out** | End this session |

## If it doesn't work

The most common message is “The username or password is wrong.” It is deliberately the same for a wrong name, a wrong password and a deactivated account, so that a stranger can't find out which names exist.

[I can't sign in](../problems/cannot-sign-in.md) goes through all the causes, including “Too many attempts”.
