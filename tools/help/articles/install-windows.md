title: Install Agent_b on Windows
desc: Download the signed installer, run it and open Agent_b for the first time.
on: Windows
keys: arm arm64 snapdragon download setup exe installer start menu administrator uac startup command line
related: choose-a-model, first-chat, app-will-not-start

## Install

1. [Download Agent_b for Windows](/download/windows).
2. Double-click `Agent_b-setup.exe` in your Downloads folder. The normal install needs no administrator prompt.
3. Agent_b opens when the install finishes. Setup then helps you [choose a model](/help/choose-a-model/).

### PCs with an ARM processor

[Download Agent_b for Windows on ARM](/download/windows-arm) instead. The file is `Agent_b-setup-arm64.exe`. To check your processor, open Windows **Settings → System → About** and read **System type**.

If you already installed the other version, its next update switches to the ARM one.

## Open it again

Search for **Agent_b** in Start. Opening it twice brings the same window forward.

> Do not use **Run as administrator**. Agent_b refuses to start with administrator rights.

## Start it with Windows

Open **File → Settings → About** and turn on **Start when I sign in**.

## Where things are kept

| Folder | What it holds |
| --- | --- |
| `%LOCALAPPDATA%\Programs\Agent_b` | The program |
| `%LOCALAPPDATA%\Agent_b` | Settings, chats, memory, logs and saved credentials |
| `%LOCALAPPDATA%\Agent_b-workspace` | Working files for chats without a chosen folder |

Paste a path into File Explorer's address bar to open it.

## Run a task from a terminal

`agentb.exe` is installed beside the app. It runs one task in the current folder with the same models, tools and credentials. It is not added to your PATH, so call it by its full path:

```
& "$env:LOCALAPPDATA\Programs\Agent_b\agentb.exe" "list the largest files here"
```

## If the install fails

A message names the reason and the log file. Logs are in `%LOCALAPPDATA%\Agent_b\logs` and start with `installer-`. It is safe to run the installer again.
