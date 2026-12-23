title: Agent_b will not start
desc: Read the start-up message, find the logs and get running again.
on: Windows
keys: crash error blank window launch logs stuck not opening administrator
related: update-or-uninstall, install-windows, model-problems

## Read the message

If Agent_b cannot start, a window called **Agent_b could not start** says what went wrong and what to do. It can take up to two minutes to appear.

Select **Try again** after you make the change. **Details** shows the reason and the last log lines, and **Copy** keeps the text.

!shot start-failed

## Try these in order

1. **Open it normally.** If you used **Run as administrator**, close it and open Agent_b from Start. It refuses to run with administrator rights. See [Run a command as administrator](/help/run-as-administrator/).
2. **Restart Windows** and open Agent_b again.
3. **Run the installer again.** [Download it](/download/windows) and double-click it. Your chats and settings stay.

## Find the logs

Paste this into File Explorer's address bar:

```
%LOCALAPPDATA%\Agent_b\logs
```

- `launcher-errors.log` says why a start failed.
- Files starting with `startup-` cover each start.
- Files starting with `installer-` cover installs and updates.

Logs can contain folder names. Read them before you share them.

## It opens but asks for my connections again

If you updated from a very old version, Agent_b keeps a copy of your old settings and starts with new ones. Your chats and memory are still there. Enter your model connections again.

## It opens but no reply comes

That is usually the model. See [Fix model problems](/help/model-problems/).
