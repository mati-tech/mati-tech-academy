---
title: Why automate with shell scripts
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Recognise tasks that are worth automating
  - Explain what a shell script is and where it runs
  - Know what shell scripts are good and bad at
  - Set up the tools for the course
skills: [bash-scripting]
sources:
  - title: "GNU Bash Reference Manual"
    url: https://www.gnu.org/software/bash/manual/bash.html
  - title: "Greg's Wiki: BashGuide"
    url: https://mywiki.wooledge.org/BashGuide
---

## Why this matters

Every IT job has repetitive work: checking disk space on twenty servers, renaming hundreds of files, collecting logs, backing up a database every night, creating user accounts. Done by hand, it's slow, boring and error-prone. A shell script does it the same way every time, at 3 a.m. if needed, and documents exactly what was done. It's one of the most practical skills in IT, from support desks to DevOps.

## What a shell script is

A **shell** is the program that reads the commands you type in a terminal. **Bash** is the most common shell on Linux (macOS uses zsh by default, which is very similar for scripting; Windows has PowerShell, and Bash through WSL). A **shell script** is a text file of commands that Bash runs one after another, with variables, conditions, loops and functions to make decisions.

```bash
#!/usr/bin/env bash
# Report disk usage and warn if the root file system is over 80% full.
usage=$(df --output=pcent / | tail -n 1 | tr -dc '0-9')
echo "Root file system is ${usage}% full"
if (( usage > 80 )); then
  echo "WARNING: clean up soon" >&2
fi
```

Everything in this script you could type by hand; the script just remembers it and adds a decision.

## Is it worth automating?

Good candidates:

- tasks you repeat (daily, weekly, or for many items);
- tasks with many steps where mistakes are easy;
- tasks that must run when nobody's there (backups, reports, monitoring);
- tasks you need to document or hand over.

A rough test: if you've done it three times by hand, write it down as a script.

## Where shell scripts shine, and where they don't

| Good at | Not good at |
| --- | --- |
| Gluing existing command-line tools together | Complex data structures and logic |
| File and process management | Large programs (hundreds of lines and up) |
| Text processing with pipes | Precise number crunching (Bash does integers only) |
| Quick, portable automation on any Linux server | Robust parsing of complex formats (use real parsers: jq for JSON, Python for the rest) |

When a script grows beyond what's comfortable, switch to Python (lesson 6.1).

## Setting up

You need a Linux environment with Bash 5: a Linux computer, WSL 2 on Windows, a virtual machine or a cloud machine. Install two helpers:

```bash
sudo apt install shellcheck jq
bash --version
```

**ShellCheck** finds common bugs in scripts (lesson 4.3); **jq** processes JSON (lesson 5.3). An editor with ShellCheck integration (such as VS Code) shows mistakes as you type.

## Common mistakes

- **Automating before understanding the task**: do it by hand once, carefully.
- **Writing huge scripts** where Python would be clearer.
- **Copying scripts from the internet** and running them without reading them, especially with `sudo`.

## Try it

List three tasks from your work or studies that you repeat, and for each say: how often, how many steps, and whether a script would help.

Possible answer: for example, "every Friday I zip the week's report files and copy them to a backup folder: 5 steps, weekly, yes"; "after each lab I delete old virtual machines: 3 steps, a script would prevent forgetting some"; "I reply to emails: not suitable".

## Summary

- Shell scripts are files of commands Bash runs for you, with logic added.
- Automate tasks that repeat, have many steps, run unattended or need documenting.
- Shell is great glue for tools, text and files; switch to Python for complex programs.
- Install ShellCheck and jq for the course.

## Key terms

- **Shell:** A program that reads and runs commands.
- **Bash:** The Bourne Again Shell, the most common Linux shell.
- **Script:** A file of commands run as a program.
- **Automation:** Making a computer do a repetitive task without manual steps.
