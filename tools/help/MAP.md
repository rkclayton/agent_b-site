# Help center article map

Served at https://agentb.app/help/. Facts come from the released `../AgentB` tree (docs, README, release notes, interface wording at the release tag). Checked against v1.88.2, and v1.88.3 for its release notes.

## Structure

What comparable help centers share (Claude Code, OpenHands, Raycast, goose, Obsidian; Cursor's docs could not be read):

- A small set of topic groups with "Get started" first. The landing page is a chooser.
- One task per article. It opens with one line, says what you need, gives numbered steps, then a way to check it worked.
- Platform differences are sections or labels inside an article.
- Setup articles end with common problems and related links. Troubleshooting is its own group.

Ours: a search box on every help page, a sidebar of groups, a list of sections, previous and next links. Search runs in the page from one static JSON file. Without JavaScript the full article list still works.

Each article: title, one-line purpose, platforms, what you need, steps, check, problems, related.

## Articles

Shots: `have` is in a delivered capture folder, `need` is requested in the planner mailbox, `none` needs no picture.

### Get started

| Article | Purpose | Shots |
| --- | --- | --- |
| install-windows | Install Agent_b on a Windows PC and open it | none |
| choose-a-model | Pick a local model or connect to a server in Setup | have: setup. need: help-setup-key |
| first-chat | Send a message, attach a file, stop a run, use shortcuts | have: chat-coding. need: help-composer |
| pair-a-phone | Link an Android phone or iPhone to the PC | have: android drawer. need: help-pair-pc, help-pair-phone |
| install-linux | Run the experimental Linux build and open it from a PC | none |

### Models and accounts

| Article | Purpose | Shots |
| --- | --- | --- |
| connect-google | Make your own Google sign-in and use Gmail, Calendar or Drive | need: help-google-form, help-google-signed-in |
| connect-microsoft | Sign in to Microsoft for Graph and Azure | need: help-microsoft-form |
| keys-and-sign-ins | Save a web API key or account sign-in | need: help-credential-key |
| connectors | Give a service a name, address and allowed methods | need: help-connectors |
| add-a-model | Add, switch and remove models and set an agent's default | have: settings-models |

### Everyday tasks

| Article | Purpose | Shots |
| --- | --- | --- |
| permissions | Answer approval cards and choose what Agent_b asks about | have: chat-approval, settings-permissions, chat-skip |
| run-as-administrator | Run one command with administrator rights | none |
| files-and-folders | Attach files, choose a folder and export results | need: help-export |
| organize-chats | Find, name, group and archive chats | need: help-chat-menu |
| schedules | Run a task later or on a repeating schedule | need: help-schedules |
| notifications | Get told on the PC, phone or Discord | need: help-notifications |
| skills | Turn on, add and write reusable instructions | need: help-skills |
| memory | See and remove what an agent remembers | need: help-memory |
| charts | Ask for charts, tables and interactive drawings | have: viz-chart |
| read-aloud | Hear replies in a Windows or Kokoro voice | need: help-voice |
| use-your-phone | Follow chats, approve and send captures from a phone | have: android chats, approval, capture. need: iPhone set |

### Fix a problem

| Article | Purpose | Shots |
| --- | --- | --- |
| app-will-not-start | Read the start-up message and find the logs | need: help-start-failed |
| model-problems | Fix a model that does not answer, refuses a key or runs out of room | none |
| phone-problems | Fix pairing and connection trouble | none |
| update-or-uninstall | Update, reinstall or remove Agent_b and its data | need: help-uninstall |
| privacy-and-diagnostics | What is stored, what is sent and how to turn diagnostics off | need: help-diagnostics |
