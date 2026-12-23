title: Answer approval cards and set permissions
desc: Decide what Agent_b may do, once, for a chat or always, and take it back later.
on: Windows, Linux
keys: allow deny approve skip ask contained safety folder access command trust revoke
related: files-and-folders, keys-and-sign-ins, use-your-phone

Agent_b can run commands and change files with your own access to the PC. Approval cards let you check first.

## Answer a card

!shot approval

Read what it wants to do. **Details** shows more.

| Choice | What it means |
| --- | --- |
| Allow once | This one time |
| For this chat | Similar requests in this chat |
| Always | The exact folder, command or credential named on the button |
| Deny | Not this time. It may ask again. |

After Agent_b reads a web page or an outside file, cards say so and leave out **Always**. Look closely at those, because outside text can try to steer the model.

## Change one chat

Select **Permissions** in the bottom bar to switch the chat.

!shot skip

- **Ask** shows cards. This is the default.
- **Skip** answers permission cards for you in this chat. Use it only when you trust the task and the files involved. Questions still come to you.
- **Contained** appears if you turn on **Contained mode** in Settings. Commands then run through a separate Windows service account, with access to the chat's folder and folders you approve.

## Change what it asks about

Open **File → Settings → Permissions**.

!shot permissions

**Ask about** has three levels:

- **Outside the chat's folder** asks when work leaves the folder.
- **File changes and commands** asks before every edit and command.
- **Every tool** asks every time.

You can also turn **Ask after reading web pages or files from outside** on or off, and add folders Agent_b may always use. Folder access includes subfolders.

## Take back an approval

Everything you chose **Always** for is listed under **Always allowed**. Select × to remove one, or **Revoke all**.

## When nobody is there to answer

A scheduled run cannot ask. Anything that would need a card is refused. Give the folder access it needs beforehand.

For the technical detail, see [Permissions and network activity](/reference/).
