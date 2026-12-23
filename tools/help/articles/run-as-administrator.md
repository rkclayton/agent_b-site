title: Run a command as administrator
desc: What to do when a task needs administrator rights on your PC.
on: Windows
keys: admin elevated elevation uac sudo access denied privileges rights install
related: permissions, app-will-not-start, files-and-folders

AgentB does not run with administrator rights. This limits what a mistaken command can do to your PC. When a task needs those rights, run that one command yourself.

## Run it yourself

1. Ask AgentB for the command:

> Give me the exact command to run as administrator, and explain what it changes.

2. Read the command. If you do not understand it, ask before you run it.
3. Right-click the Windows **Start** button and choose **Terminal (Admin)**.
4. Windows asks for permission. Select **Yes**.
5. Paste the command and press **Enter**.
6. Copy the result into the chat so AgentB can carry on.

Close the administrator window when you are done.

## Do not start AgentB as administrator

It refuses to start that way. If you used **Run as administrator**, close the message and open AgentB from Start.

## If you see "Access is denied"

The file or setting may belong to Windows or another user. An approval card in AgentB cannot grant administrator rights. Use the steps above, or ask for a way that does not need them.
