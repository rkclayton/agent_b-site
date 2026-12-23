title: Run a command as administrator
desc: What to do when a task needs administrator rights on your PC.
on: Windows
keys: admin elevated elevation uac sudo access denied privileges rights install
related: permissions, app-will-not-start, files-and-folders

Agent_b does not run with administrator rights. This limits what a mistaken command can do to your PC. When a task needs those rights, run that one command yourself.

## Run it yourself

1. Ask Agent_b for the command:

> Give me the exact command to run as administrator, and explain what it changes.

2. Read the command. If you do not understand it, ask before you run it.
3. Right-click the Windows **Start** button and choose **Terminal (Admin)**.
4. Windows asks for permission. Select **Yes**.
5. Paste the command and press **Enter**.
6. Copy the result into the chat so Agent_b can carry on.

Close the administrator window when you are done.

## Do not start Agent_b as administrator

It refuses to start that way. If you used **Run as administrator**, close the message and open Agent_b from Start.

## If you see "Access is denied"

The file or setting may belong to Windows or another user. An approval card in Agent_b cannot grant administrator rights. Use the steps above, or ask for a way that does not need them.
