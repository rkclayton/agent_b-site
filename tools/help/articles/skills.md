title: Use skills
desc: Turn on ready-made instructions for repeat jobs, or have Agent_b write one for you.
on: Windows, Linux
keys: skill.md automation recipe instructions ledger price watch research summarize capture flow
related: schedules, memory, use-your-phone

A skill is a set of saved instructions for one kind of job. Agent_b reads it when your request matches, so you do not have to explain the job each time.

## Included skills

| Skill | What it does |
| --- | --- |
| action-items | Turns notes into decisions, actions and open questions |
| agent_b | Looks up how the app itself works |
| debug | Finds a bug before fixing it |
| ledger | Files purchases and bills and answers spending questions |
| page-watch | Tells you when a web page changes |
| price-watch | Watches a price or compares sellers |
| research | Answers current questions from several sources |
| review | Checks changed code without fixing it |
| summarize | Summarizes files, pages or pasted text |
| test-first | Writes a failing test before the code |
| write-skill | Turns a repeated task into a skill |

You can name one: "Use price-watch for this."

## Turn skills on or off

!shot skills

1. Open **File → Settings → Agents & models**.
2. In the agent's row, open **Skills**.
3. Use the switches, then save.

## Make your own

1. Do the job once in a chat, until you like the result.
2. Say "Turn this into a skill" and describe when to use it.
3. Review the **Add skill** card and approve it.

Try the skill in a new chat with a request that does not name it. If Agent_b misses it, ask for a clearer description.

A skill is a folder with a `SKILL.md` file. The [skill format](https://github.com/rkclayton/agent_b/blob/main/docs/SKILLS.md) is documented for people who like to write them by hand.

> Only add skills you trust. A skill's instructions guide what Agent_b does. Commands it runs still follow your permissions.

## Process scans and dropped files

A skill can also handle captures from your phone or files dropped into a PC folder. Ask for a "capture flow" and say what should happen to each file. For a folder, give its full path. The included **ledger** skill accepts receipt photos and PDFs from a paired phone.
