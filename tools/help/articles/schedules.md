title: Schedule a task
desc: Have Agent_b run something later or on a repeating schedule.
on: Windows, Linux
keys: cron job recurring reminder daily weekly automatic alarm repeat timer
related: notifications, skills, permissions

## Set it up in a chat

Say what to do and when:

> Every weekday at 9am, check this page and tell me if the price changed.

> In 30 minutes, run the tests again and tell me the result.

You can use times such as `in 30m`, `every 6h` or `weekdays at 9am`. If the task should use a [skill](/help/skills/), name it.

Agent_b has to be running when a schedule is due. To help with that, turn on **Start when I sign in** in **Settings → About**.

## See and change schedules

!shot schedules

Select the clock on the chat. From there you can:

- **Run now**
- **Edit schedule**, with **Preview next run** to check the time
- **Pause** or **Resume**
- **Open last run**
- **Delete schedule**

You can also ask in chat: "Pause the price check."

## Make sure it can finish

A scheduled run has nobody to ask, so anything that would show an approval card is refused. Before you rely on it, use **Run now** and check the result. Add folders it needs in **Settings → Permissions**.

## Get told about it

Turn on **Scheduled results** in **Settings → Notifications**. A check that finds nothing new can stay silent. See [Get notifications](/help/notifications/).

## If it did not run

Open the schedule and read its last result.

- **Skills are switched off for this agent.** Turn skills on for the agent in **Settings → Agents & models**.
- **Retry pending.** The model's server did not answer. Agent_b tries again later in the same period.
- **Reached its time limit.** Make the task smaller, or split it in two.
