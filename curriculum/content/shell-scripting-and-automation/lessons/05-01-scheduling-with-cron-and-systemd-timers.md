---
title: Scheduling with cron and systemd timers
module: 5
position: 1
minutes: 30
objectives:
  - Schedule jobs with crontab and read cron expressions
  - Avoid the environment and PATH pitfalls of cron
  - Create a systemd service and timer
  - Monitor scheduled jobs and their failures
skills: [robust-automation]
sources:
  - title: "crontab(5) manual page"
    url: https://man7.org/linux/man-pages/man5/crontab.5.html
  - title: "systemd.timer manual"
    url: https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html
  - title: "systemd.time: calendar events"
    url: https://www.freedesktop.org/software/systemd/man/latest/systemd.time.html
---

## Why this matters

The real power of automation is that it runs when you're not there: backups at night, reports every Monday, cleanups every hour. Linux has two schedulers: the classic **cron**, available everywhere, and **systemd timers**, with better logging and control. Both are simple once you know their pitfalls, and those pitfalls are why "the script works when I run it but not from cron" is a classic.

## cron

Edit your schedule with `crontab -e` (list with `crontab -l`). Each line is five time fields and a command:

```text
# ┌ minute (0–59)
# │ ┌ hour (0–23)
# │ │ ┌ day of month (1–31)
# │ │ │ ┌ month (1–12)
# │ │ │ │ ┌ day of week (0–7, 0 and 7 = Sunday)
# │ │ │ │ │
  30 2 * * *     /home/mati/bin/backup.sh
  */15 * * * *   /home/mati/bin/check-disk.sh
  0 9 * * 1      /home/mati/bin/weekly-report.sh
  0 0 1 * *      /home/mati/bin/monthly-cleanup.sh
```

| Expression | Runs |
| --- | --- |
| `30 2 * * *` | Every day at 02:30 |
| `*/15 * * * *` | Every 15 minutes |
| `0 9 * * 1` | Mondays at 09:00 |
| `0 9 * * 1-5` | Weekdays at 09:00 |
| `0 0 1 * *` | Midnight on the 1st of each month |

Times are in the server's time zone (check with `timedatectl`). System-wide jobs go in `/etc/cron.d/` files, which have an extra **user** field, and there are folders such as `/etc/cron.daily/`.

## cron pitfalls

- **Minimal environment:** cron runs with a tiny `PATH` (often just `/usr/bin:/bin`) and without your shell settings. Use **absolute paths** in crontabs and scripts, or set `PATH=` at the top of the crontab or the script.
- **No terminal:** no prompts, no colours; the current directory is your home folder. `cd` explicitly in the script.
- **Lost output:** cron mails output to the user if mail is configured; otherwise it vanishes. Redirect it: `30 2 * * * /home/mati/bin/backup.sh >> /home/mati/logs/backup.log 2>&1`.
- **`%` is special** in crontab lines (it means newline): escape it as `\%` in commands like `date +\%F`, or move the command into the script.
- **Overlapping runs:** a job every 5 minutes that sometimes takes 10 runs twice at once. Use a lock (lesson 5.2): `flock -n /tmp/job.lock /home/mati/bin/job.sh`.

## systemd timers

On systemd-based Linux, a **timer** starts a **service**. Two small files in `/etc/systemd/system/` (or `~/.config/systemd/user/` for user timers):

```ini
# /etc/systemd/system/backup.service
[Unit]
Description=Nightly backup

[Service]
Type=oneshot
ExecStart=/usr/local/bin/backup.sh
User=backup
```

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Run the backup every weekday at 02:30

[Timer]
OnCalendar=Mon..Fri *-*-* 02:30:00
Persistent=true
RandomizedDelaySec=10min

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now backup.timer
systemctl list-timers                     # next and last runs
journalctl -u backup.service              # output of every run
sudo systemctl start backup.service       # run it now, to test
```

Check what a calendar expression means before relying on it:

```bash
systemd-analyze calendar --iterations=2 "Mon..Fri *-*-* 02:30:00"
```

```text
Normalized form: Mon..Fri *-*-* 02:30:00
    Next elapse: Mon 2026-12-14 02:30:00 MSK
   Iteration #2: Tue 2026-12-15 02:30:00 MSK
```

(Shown in the time zone of the machine that ran it.) Advantages over cron:

- output goes to the **journal** automatically;
- **`Persistent=true`** runs a missed job after the machine was off;
- a timer won't start the service again while it's still running;
- `RandomizedDelaySec` spreads load when many machines run the same job;
- the service can run as a dedicated user with resource limits and sandboxing options.

## Knowing it worked

A silent failure in a nightly job can go unnoticed for weeks. Make jobs:

- **exit non-zero on failure** (lesson 4.1), so systemd marks the run failed and `systemctl --failed` shows it;
- **log** what they did (lesson 4.2);
- **alert** someone: an `OnFailure=` unit that sends a message, an email or chat webhook from the script, or a "heartbeat" monitoring service the job pings on success (so missing pings raise an alert).

## Common mistakes

- **Relative paths and missing `PATH`** in cron jobs.
- **Unescaped `%`** in crontab lines.
- **No logging or alerting**, so failures go unnoticed.
- **Overlapping runs** of long jobs.
- **Time-zone confusion** between servers and users.

## Try it

1. Write a crontab line that runs `/opt/scripts/report.sh` at 18:45 on weekdays and appends all output to `/var/log/report.log`.
2. Your script runs fine by hand but fails from cron with `jq: command not found`. Why, and what are two fixes?

Possible answers: 1. `45 18 * * 1-5 /opt/scripts/report.sh >> /var/log/report.log 2>&1`. 2. cron's minimal `PATH` doesn't include where `jq` is installed (for example `/usr/local/bin`). Fix: set `PATH=/usr/local/bin:/usr/bin:/bin` at the top of the crontab or the script, or call `jq` by its absolute path (`command -v jq` shows it).

## Summary

- cron uses five fields (minute, hour, day, month, weekday); edit with `crontab -e`.
- Use absolute paths, set PATH, redirect output, escape `%`, and lock long jobs.
- systemd timers pair a `.timer` with a `.service`, log to the journal, catch up with `Persistent=true` and prevent overlaps.
- Exit codes, logs and alerts make sure failures are noticed.

## Key terms

- **cron:** The classic Unix job scheduler.
- **crontab:** A file of scheduled commands.
- **systemd timer:** A unit that starts a service on a schedule.
- **OnCalendar:** The systemd setting describing when a timer fires.
- **Heartbeat monitoring:** Alerting when a job fails to check in.
