---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Apply a checklist to any script before using it in production
  - Show the course outcomes in a final quiz
skills: [bash-scripting, text-processing, robust-automation]
sources:
  - title: "GNU Bash Reference Manual"
    url: https://www.gnu.org/software/bash/manual/bash.html
  - title: "ShellCheck"
    url: https://www.shellcheck.net/
---

## You've reached the end

You started with a first script. Now you can quote correctly, take arguments and options, read input, make decisions, loop safely over files and lines, write functions, process logs, CSV and JSON with pipelines, make scripts robust with strict mode, traps, locks and atomic writes, lint, trace and test them, schedule them with cron or systemd timers, and decide when Python is the better tool.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. First scripts | Write executable scripts with variables, quoting, arguments, redirection and exit codes |
| 2. Logic | Use `if`, `[[ ]]`, `(( ))`, `case`, safe loops, functions with `local`, and arrays |
| 3. Text processing | Search with grep and regexes; edit with sed; compute with awk; rank with sort and uniq; act on files with find and xargs |
| 4. Robust scripts | Use strict mode and traps; parse options with getopts; log; lint with ShellCheck; trace with `bash -x`; test |
| 5. Automation in practice | Schedule with cron and timers; use temp files, locks, atomic writes and rotated backups; call APIs with curl and jq |
| 6. Beyond Bash | Recognise when to use Python; build, deploy and maintain a complete automation |

## The production checklist

Before a script runs unattended:

- [ ] `#!/usr/bin/env bash` and `set -euo pipefail`
- [ ] Every variable expansion quoted; arrays as `"${arr[@]}"`
- [ ] Usage message, option parsing and input validation; exit codes 0 / non-zero
- [ ] Results to stdout, logs and errors to stderr, with timestamps
- [ ] Temp files with `mktemp` and an `EXIT` trap; atomic replacements; locks for scheduled jobs
- [ ] Destructive actions have a dry run and guards (`${dir:?}`, existence checks)
- [ ] Absolute paths or an explicit `PATH`; no prompts
- [ ] Secrets from the environment or protected files, never logged
- [ ] ShellCheck clean; tests for the important behaviour
- [ ] Scheduled with logging and alerting; documented with an owner

## Where to go next

- **Linux administration** in depth: services, users, networking.
- **Containers and CI/CD**: scripts run in pipelines and containers everywhere.
- **Infrastructure as code** and configuration management (Ansible) for managing many machines.
- **Python** for larger automation.

## Common mistakes to avoid from now on

- Unquoted variables and loops over `ls`.
- Silent failures: no strict mode, no exit codes, no alerts.
- Deleting without a dry run.
- Parsing JSON or CSV with regexes.

## Try it

Take a script you've written during the course (or at work) and go through the production checklist line by line. Fix every unchecked item and run ShellCheck on the result.

## Summary

- Small, careful scripts save hours and prevent mistakes.
- Quoting, strict mode, validation, logging, locking and testing make them safe to run unattended.
- Use the right tool: Bash for glue, jq for JSON, Python for logic.

## Key terms

- **Idempotent script:** A script that can run repeatedly with the same result.
- **Unattended job:** A task that runs without anyone watching.
