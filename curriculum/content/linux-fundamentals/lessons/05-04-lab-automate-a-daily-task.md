---
title: "Lab: automate a daily task"
module: 5
position: 4
minutes: 60
objectives:
  - Write a backup script that uses variables, arguments, conditions, loops and a log file
  - Test a script's normal path, its limits and its error path before trusting it
  - Schedule a script with cron and check that it ran
  - Restore files from a backup to prove it works
skills: [bash-scripting, linux-shell-files]
sources:
  - title: "Ubuntu manpage: crontab(5)"
    url: https://manpages.ubuntu.com/manpages/noble/man5/crontab.5.html
  - title: "Ubuntu community help: CronHowto"
    url: https://help.ubuntu.com/community/CronHowto
  - title: "GNU tar manual"
    url: https://www.gnu.org/software/tar/manual/
---

## Why this matters

Everything in this course comes together here. You'll build a small tool that real administrators run on real machines: a **daily backup**. It packs a folder into a dated archive, keeps only the newest copies so the disk doesn't fill up, writes a log, and runs by itself every night. Then you'll do the step most people skip: **restore** from it, because a backup you've never restored is only a hope.

You need a Linux machine where you can install `cron` (a VM, WSL or a cloud server). The scripting parts work anywhere.

## Step 1: Plan before you type

| Question | Our answer |
| --- | --- |
| What gets backed up? | A folder, `~/Documents` by default, or any folder given as the first argument |
| Where to? | `~/backups` by default, or the second argument |
| How many copies to keep? | 7 by default, or the third argument |
| What does each archive look like? | `Documents-2026-12-01_023000.tar.gz`: folder name, date and time |
| How do we know it worked? | A line in `~/backups/backup.log` for every run, and exit status 0 |
| What if the folder doesn't exist? | Log an error, print it to stderr, exit with status 1 |

## Step 2: The script

Create the folder for your own scripts and open a new file:

```bash
mkdir -p ~/bin
nano ~/bin/backup.sh
```

Type (or paste) the script:

```bash
#!/usr/bin/env bash
# backup.sh: archive a folder into a dated .tar.gz, keep the newest copies, log the result.
# Usage: backup.sh [SOURCE_DIR] [BACKUP_DIR] [KEEP]
set -euo pipefail

source_dir="${1:-$HOME/Documents}"
backup_dir="${2:-$HOME/backups}"
keep="${3:-7}"
log_file="$backup_dir/backup.log"

log() {
  echo "$(date '+%F %T') $1" >> "$log_file"
}

mkdir -p "$backup_dir"

if [ ! -d "$source_dir" ]; then
  log "ERROR source folder $source_dir not found"
  echo "Source folder $source_dir not found" >&2
  exit 1
fi

name="$(basename "$source_dir")-$(date +%Y-%m-%d_%H%M%S).tar.gz"
tar -czf "$backup_dir/$name" -C "$(dirname "$source_dir")" "$(basename "$source_dir")"
size=$(du -h "$backup_dir/$name" | cut -f1)
log "OK created $name ($size)"

# Delete all but the newest $keep backups of this folder
old=$(ls -1t "$backup_dir"/"$(basename "$source_dir")"-*.tar.gz | tail -n +$((keep + 1)))
for file in $old; do
  rm -- "$file"
  log "OK deleted old backup $(basename "$file")"
done

echo "Backup saved: $backup_dir/$name ($size)"
```

What each part does, and where you met it:

- `set -euo pipefail` stops the script at the first failing command, on unset variables, and on failures inside pipes (lesson 5.2).
- `${1:-$HOME/Documents}` means "the first argument, or `$HOME/Documents` if there isn't one". Quoting every `"$variable"` keeps paths with spaces in one piece.
- `log()` is a **function**: a named block of commands. `>>` appends to the log (lesson 5.1); `date '+%F %T'` prints a timestamp like `2026-12-01 02:30:00`.
- `[ ! -d "$source_dir" ]` tests "is not a directory"; `>&2` sends the message to stderr; `exit 1` reports failure.
- `tar -czf` **c**reates a g**z**ipped archive in a **f**ile. `-C` makes tar change into the parent folder first, so the archive contains `Documents/...` instead of the full path.
- `ls -1t` lists newest first, and `tail -n +8` (with `keep` 7) prints from the 8th line on: everything older than the newest 7. The loop deletes those.

Save (**Ctrl + O**, Enter, **Ctrl + X**) and make it executable:

```bash
chmod +x ~/bin/backup.sh
ls -l ~/bin/backup.sh
```

## Step 3: Test it, three ways

**The normal path.** Make some files to back up, run the script, and look at what it made:

```bash
echo "Meeting notes" > ~/Documents/notes.txt
echo "Shopping list" > ~/Documents/list.txt
~/bin/backup.sh
ls -lh ~/backups
cat ~/backups/backup.log
```

You should see `Backup saved: ...`, one `.tar.gz` file and an `OK created` line in the log.

**The limit.** Does it really keep only the newest copies? Run it four times keeping 3 (the `sleep 1` makes each file name different):

```bash
for i in 1 2 3 4; do
  ~/bin/backup.sh ~/Documents ~/backups 3
  sleep 1
done
ls ~/backups
grep deleted ~/backups/backup.log
```

Only three archives should be left, and the log shows the deleted one.

**The error path.** Give it a folder that doesn't exist:

```bash
~/bin/backup.sh ~/no-such-folder || echo "exit status: $?"
tail -n 1 ~/backups/backup.log
```

You should see the error message, `exit status: 1`, and an `ERROR` line in the log. A script that fails loudly is much safer than one that fails silently.

## Step 4: Restore from a backup

List what's inside an archive without unpacking it, then restore it into a test folder and compare:

```bash
echo "Meeting notes" > ~/Documents/notes.txt
~/bin/backup.sh
latest=$(ls -1t ~/backups/Documents-*.tar.gz | head -n 1)
tar -tzf "$latest"
mkdir -p ~/restore-test
tar -xzf "$latest" -C ~/restore-test
diff -r ~/Documents ~/restore-test/Documents && echo "Restore matches the original"
```

`-t` lists, `-x` extracts. `diff -r` compares two folders and prints nothing when they match. Restore into a test folder first, never straight over the originals: if the backup is older, you'd overwrite newer work.

## Step 5: Schedule it with cron

**cron** is a service that runs commands on a schedule. Each user has a **crontab** (cron table). Install cron if needed and open yours:

```bash
sudo apt install cron
crontab -e
```

(The first time, it asks which editor to use: pick nano.) Each line is a schedule followed by a command. Add this line at the end, using your own user name in the paths:

```text
30 2 * * * /home/anna/bin/backup.sh >> /home/anna/backups/cron.log 2>&1
```

This runs the backup every day at 02:30, and saves its output and errors in `cron.log`. The five time fields are:

| Field | Allowed values | In our line |
| --- | --- | --- |
| Minute | 0–59 | `30` |
| Hour | 0–23 | `2` |
| Day of the month | 1–31 | `*` (every day) |
| Month | 1–12 | `*` (every month) |
| Day of the week | 0–7 (0 and 7 are Sunday) | `*` (every day of the week) |

More examples:

| Line starts with | Runs |
| --- | --- |
| `0 9 * * 1-5` | At 09:00, Monday to Friday |
| `*/15 * * * *` | Every 15 minutes |
| `0 0 1 * *` | At midnight on the 1st of every month |
| `@reboot` | Once, when the machine starts |

Check what's installed with `crontab -l`. For the full rules, see `man 5 crontab`.

> [!WARNING]
> Jobs run by cron don't get your normal shell setup. `PATH` is very short, there's no terminal, and nobody sees the output. So: use **full paths** for scripts and files, redirect output to a log (`>> file 2>&1`), and write `%` as `\%` if it appears in the crontab line itself, because cron treats `%` as a special character there. Keeping the logic inside a script, as we did, avoids most of these problems.

### Did it run?

Don't wait until 02:30 to find out. Temporarily add a line that runs every two minutes, `*/2 * * * * /home/anna/bin/backup.sh >> /home/anna/backups/cron.log 2>&1`, wait, and check:

```bash
ls -lt ~/backups | head -n 5
tail ~/backups/backup.log
cat ~/backups/cron.log
journalctl -u cron --since today | tail -n 5
```

Once it works, remove the test line with `crontab -e`, leaving the daily one.

> [!NOTE]
> On systemd distributions, **timers** are a modern alternative to cron, with logs in the journal (`journalctl`) and `systemctl list-timers` to see what's scheduled. Cron is simpler to start with and works almost everywhere.

## Step 6: Make it yours (optional extensions)

- Back up two folders by calling the script twice in the crontab with different arguments.
- Copy the newest archive to another machine with `scp` (lesson 5.3), so one broken disk can't destroy both the files and their backup.
- Skip the run, with a log line, if the disk is more than 90% full (use your `disk-check` idea from lesson 5.2).

## Summary

- A good script has defaults, takes arguments, checks for errors, logs what it did, and exits with a meaningful status.
- Test the normal path, the limits and the error path before trusting a script.
- `tar -czf` creates archives, `tar -tzf` lists them, `tar -xzf ... -C` restores them; always test a restore.
- `crontab -e` schedules jobs with five fields: minute, hour, day of month, month, day of week.
- Cron jobs need full paths and redirected output; check the logs to confirm they ran.

## Key terms

- **cron:** A service that runs commands on a schedule.
- **crontab:** A user's table of scheduled cron jobs, edited with `crontab -e`.
- **tar archive:** One file that bundles many files and folders, often compressed with gzip (`.tar.gz`).
- **Function:** A named block of commands in a script that can be called like a command.
- **Restore test:** Recovering files from a backup to prove the backup works.
