---
title: "Capstone: an automation toolkit for a small team"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

A small team (an office, a student lab, a web agency) runs a few Linux servers and does routine work by hand. Build them a toolkit of scripts that automates three real routines, runs unattended, reports problems, and is documented and tested well enough that someone else can maintain it.

## Choose three routines

At least one from each group:

- **Maintenance:** backups with rotation and verification; log compression and cleanup; disk-space cleanup of temporary files; user account creation from a CSV file.
- **Monitoring and reporting:** a daily health check (disk, services, URLs, certificate expiry); a weekly log analysis report; a report of large or old files.
- **Integration:** posting alerts or reports to a chat webhook; fetching data from an API and producing a CSV; syncing a folder to a backup server.

## Requirements

1. **Requirements document** for each routine: what it does, inputs, outputs, schedule, exit codes, and what happens on failure.
2. **Scripts** following the production checklist (lesson 6.3): strict mode, quoting, options with `-h`, validation, logging, temp files with traps, locks, atomic writes, dry runs for anything destructive, no hard-coded secrets.
3. **A shared library** (`lib.sh` sourced by the scripts) with common functions such as `log`, `die` and `require_command`.
4. **Scheduling** with systemd timers (or cron with justification), with logs in the journal or files.
5. **Alerting** on failure through at least one channel, tested by causing a failure on purpose.
6. **Quality:** ShellCheck clean; at least 15 automated tests across the scripts; a CI workflow running ShellCheck and tests.
7. **One Python component**, where Python is clearly the better choice (for example CSV processing or an API integration), with an explanation of why.
8. **Documentation:** a README with installation, configuration, schedules, logs, alerts and troubleshooting; and a short "runbook" for the most likely failure.

## What to hand in

1. A link to the repository and a passing CI run.
2. A report (in the repository) of 4–6 pages: the routines and their requirements, design decisions, how you made the scripts safe, test strategy and results, evidence of scheduled runs and alerts (logs or screenshots without secrets), and a reflection on what you would improve.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear requirements for three real routines | 10 |
| Robust, readable scripts that follow the checklist | 25 |
| Shared library and sensible structure | 5 |
| Scheduling, logging and tested alerting | 15 |
| Tests, ShellCheck and CI | 20 |
| Python component with justification | 10 |
| Documentation, runbook and report | 15 |
