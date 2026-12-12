---
title: A professional command-line tool
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Write `mkbackup`, a backup tool for folders:

```text
Usage: mkbackup [-d DEST] [-k KEEP] [-x PATTERN]... [-n] [-v] [-h] SOURCE...
```

- `-d DEST`: destination folder (default `~/backups`);
- `-k KEEP`: number of archives to keep per source (default 7);
- `-x PATTERN`: exclude pattern, may be given several times (passed to `tar --exclude`; collect them in an array);
- `-n`: dry run; `-v`: verbose; `-h`: help.

Requirements:

1. Strict mode, a usage message, validation of every option and argument, exit codes 0/1/2.
2. One timestamped `.tar.gz` per source, written as `.part`, verified with `tar -tzf`, then renamed.
3. Rotation keeping only the newest KEEP archives per source.
4. A lock so two runs can't overlap; an `EXIT` trap that removes partial files.
5. Timestamped logging to stderr, and a final summary (sources, archives created and removed, total size).
6. At least six automated tests (bats or a test script) covering: help, bad option, missing source, a normal run, rotation, and dry run changing nothing.
7. ShellCheck clean; a README with examples.

## What to hand in

A link to a repository with the script, tests and README, and a text answer with sample runs and the test output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct option parsing, validation and exit codes | 5 |
| Safe archive creation, verification and rotation | 5 |
| Locking, cleanup trap and logging | 4 |
| Six or more passing automated tests | 4 |
| ShellCheck-clean code and a useful README | 2 |
