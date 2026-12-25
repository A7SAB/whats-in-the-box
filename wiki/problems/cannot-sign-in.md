# I can't sign in

[Wiki](../README.md) › Troubleshooting

Find the message that you see. If you only want to look inside a box, you may not need to sign in at all: [scan its label](../everyday/scanning.md).

## “The username or password is wrong.”

The application gives this answer in four different cases, and doesn't say which one. Otherwise a stranger could find out which names exist.

| Possible cause | How to check |
| --- | --- |
| A typing mistake | Is Caps Lock on? Is the keyboard in the right language? On a phone, does it put a capital at the start, or a space at the end? |
| Another username | Try your email address instead. Or look in the message that your administrator sent you |
| The password was changed | Did you get a temporary one? Then only that one works |
| Your account was deactivated | Only an administrator can see this |

**You forgot it?** Ask an administrator for a temporary password. The application can't send you a new one by email.

## “Too many attempts. Try again in 15 minutes.”

After five wrong passwords, the account is closed for your device for 15 minutes. This stops somebody who tries thousands of them.

**What to do:** wait. Trying again earlier doesn't help, not even with the right password. A new password from the administrator doesn't shorten the time either.

If you didn't try at all and see this message, somebody else in your network may be guessing passwords. Tell your administrator.

## “Your password is temporary. Choose your own to continue.”

This is normal the first time, and after an administrator has reset your password. Type the temporary one once more, and then your own twice.

“That isn't your current password.” means that the first of the three fields is wrong.

## The six-digit code isn't accepted

| Possible cause | What to do |
| --- | --- |
| The code was already used | Each works once. Wait for the next one, at most 30 seconds |
| The clock of your phone is wrong | Set date and time to automatic. The codes depend on it |
| You waited too long | The code must come within 5 minutes after the password. Start again |
| The app has several accounts | Look for the one with the name of your inventory |
| It doesn't work for anybody | The clock of the server is wrong. Tell your administrator: `timedatectl` |

**You don't have your phone?** Type one of your recovery codes instead. Each works once. If you have none, ask an administrator to turn off two-step sign-in for you.

## It asks you again and again

| What you see | Why |
| --- | --- |
| The sign-in page, after a pause | You are signed out after 30 minutes without activity, or whatever your administrator has set |
| The sign-in page every morning | After 12 hours you are always signed out |
| “Confirm it's you”, on your own phone | You want to do more than everyday things. This is normal |
| The sign-in page after each click | Your browser doesn't accept cookies. Allow them for this site, and don't use a private window |

## “Accounts with administrative access must set this up before continuing.”

Your administrator requires two-step sign-in for accounts like yours. You can't skip it. Follow [Turn on two-step sign-in](../everyday/signing-in.md#turn-on-two-step-sign-in).

## The page doesn't even open

That is a different problem: [The site doesn't open, or gives a warning](site-does-not-open.md).

## An administrator is locked out

If there is another administrator, they can [help in the browser](../administration/users-and-roles.md#help-somebody-who-cant-get-in). Otherwise, somebody with access to the server can do it there, in the folder of the application:

```
./inventoryctl user list
./inventoryctl user reset-password lina
./inventoryctl user reset-2fa lina
```

The first command shows all accounts. The second asks for a temporary password. The third is needed only if the phone is lost too.

**Nobody is an administrator any more?** Make a new one:

```
./inventoryctl create-admin rescue
```
