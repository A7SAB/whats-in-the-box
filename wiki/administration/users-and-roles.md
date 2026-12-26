# Users and roles

[Wiki](../README.md) › Administration

Everybody who changes something in the inventory needs an account of their own. This page shows how to add people, how to help them when they can't get in, and what to do when somebody leaves.

[Accounts, roles and permissions](../concepts/permissions.md) explains how the parts fit together. Read it first if you want to change what people may do.

**You need** “Create, edit and deactivate users” for accounts, and “Manage roles and grant extra permissions” for roles. Administrators have both.

## Add a user

1. Open **Administration**, **Users**, and select **Add user**.

    ![The form for a new user: username, temporary password, role, what each role can do, and extra permissions](../../docs/images/manual-user-form.png)

2. Type a username (**1**). Short and simple works best, such as `nina`. An email address is optional. With one, the person can sign in with that too.
3. Type a temporary password of at least 12 characters (**2**).
4. Choose the role (**3**). Open **What each role can do** (**4**) if you aren't sure. For most colleagues, Standard User is right.
5. Leave **Extra permissions** (**5**) empty. You can always add one later.
6. Select **Add user**.

    **What you see:** “Created nina. They choose their own password when they first sign in.”

7. Give the person the address of the inventory, the username and the temporary password. The application doesn't send an email. Tell them the password in person or by phone, not in the same message as the username.

| Message | Cause | What to do |
| --- | --- | --- |
| “This username is already taken.” | Somebody has it, perhaps in capitals, perhaps a deactivated account | Look in the list. If the person has come back, activate the old account instead |
| “This password is too short. It must contain at least 12 characters.” | Temporary passwords follow the same rules | Use a few words |
| “The password is mostly your username. Choose something else.” | Such as `nina` with `nina12345678` | Choose something unrelated |

> [!WARNING]
> Don't share one account between several people. The history then can't say who took the firewall, and one person who leaves means a new password for everybody.

## Choose a role

| Role | Give it to |
| --- | --- |
| **View Only** | People who only look things up |
| **Standard User** | Everybody who uses, adds or moves equipment |
| **Inventory Manager** | The person who is responsible for the equipment, and has to know who has what |
| **Administrator** | The one or two people who look after accounts, settings and backups |

Have at least **two** administrators. If one is on holiday or loses their phone, the other can help. With one, you need access to the server itself.

## Let one person do more

Sara also has to follow who has what, but should otherwise stay a Standard User:

1. Open Sara's page under **Users**.
2. Under **Extra permissions**, tick **See who has what, and what was given out**.
3. Select **Save user**.

It works from her next click. Her role, and everybody else with it, stays the same.

You can't take away a permission from one person. Give them another role, or make a role for this case.

## Change what a role may do

Open **Administration**, **Roles**, and select the role. Tick or clear permissions, and save. This changes it **for everybody with this role**, at once.

**Example:** Standard Users shouldn't delete things. Open Standard User, clear **Archive and delete items**, and save. The buttons disappear for all of them.

**Add role** makes a new one with any mix. A useful one is “Warehouse”, with only *Put, take and check by scanning a QR label* and *Print labels*.

| Message | Meaning |
| --- | --- |
| “Built-in roles can't be deleted.” | The four roles from the installation stay. You can change the first three |
| “People still have this role. Give them another role first.” | You can only delete a role that nobody has |
| The Administrator role can't be changed | It always has everything. Otherwise you could take away your own access for good |

## Help somebody who can't get in

Open the person's page under **Users**, and look under **Sign-in**:

| What happened | What to do | What it does |
| --- | --- | --- |
| They forgot their password | Type a temporary one, and select **Set temporary password** | It signs them out everywhere. They choose a new one when they sign in |
| They lost the phone with the authenticator app | **Turn off two-step sign-in** | Their password is enough, until they turn it on again with the new phone |
| They lost a phone that stays signed in | **Remove** it from the list of devices | It is signed out at once |
| “Too many attempts” | Wait 15 minutes | It passes by itself. A new password doesn't shorten it |

> [!CAUTION]
> Make sure that you are talking to the right person before you set a password or turn off two-step sign-in. A stranger who calls and says “I'm Sara, I lost my phone” is a common trick. Call back on a number that you know.

## Somebody leaves

1. Open their page. It says how much they still have to put back, and how many personal things are under their name. **Show them** lists those.
2. Get everything back. Put it back in the inventory, or hand it to somebody else.
3. For personal things that they take along, archive them, or change the owner if the thing stays.
4. Select **Deactivate account**.

**What you see:** “sara can no longer sign in.”

**What changed:** they are signed out on all devices. The account stays in the list, and their name stays in the history. You can activate it again.

Accounts can't be deleted. If they could, the audit log would have entries from nobody.

## When you can't change an account

| Message | Why | What to do |
| --- | --- | --- |
| “You can't deactivate your own account.” | You could lock yourself out by accident | Ask another administrator |
| “You can't change your own role or permissions. Ask another administrator.” | Nobody should be able to promote themselves | Ask another administrator |
| “This is the last active administrator. Make someone else an administrator first.” | Without one, nobody could manage the system | Add another administrator first |

If nobody can sign in as an administrator any more, somebody with access to the server can help: see [An administrator is locked out](../problems/cannot-sign-in.md#an-administrator-is-locked-out).
