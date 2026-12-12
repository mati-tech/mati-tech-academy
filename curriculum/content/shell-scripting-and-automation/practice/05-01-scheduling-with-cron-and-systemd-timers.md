---
title: Schedule and monitor a job
kind: homework
submit: text
points: 15
minutes: 90
---

## Task

Use your `mkbackup` tool (or another script from the course) on a Linux machine you control.

1. Schedule it with **cron** to run every day at 01:30, with all output appended to a log file. Show your crontab line and explain each field. Use absolute paths and set `PATH`.
2. Schedule it instead with a **systemd user timer** (`~/.config/systemd/user/`), running weekdays at 01:30 with `Persistent=true`. Show both unit files and the output of `systemctl --user list-timers`. (If you can't use systemd, explain why and do step 4 with cron.)
3. Use `systemd-analyze calendar` to show the next three run times of your schedule.
4. Make a run fail on purpose (for example a missing source folder). Show how you find the failure: the log file for cron, `journalctl --user -u …` and `systemctl --user status` for the timer.
5. Add a simple alert on failure: for example, the script sends a message to a chat webhook or writes to a "failures" file that you check, or use `OnFailure=` with a small notification service. Show it working.
6. Compare cron and systemd timers in a short paragraph: which would you choose for this job, and why?

## What to hand in

Your crontab line, unit files, command output for each step, and your comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct cron schedule with paths and logging | 3 |
| Correct timer and service units, listed and analysed | 4 |
| Failure found through logs | 3 |
| Working failure alert | 3 |
| Reasoned comparison | 2 |
