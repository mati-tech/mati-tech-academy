---
title: A file information tool
kind: homework
submit: text
points: 10
minutes: 60
---

## Task

Write `fileinfo.sh` that takes one or more paths as arguments and, for each, prints one line:

```text
PATH  TYPE  SIZE_BYTES  LINES
```

where TYPE is `file`, `dir` or `missing`, SIZE_BYTES is the size for files (`-` otherwise), and LINES the line count for files (`-` otherwise).

1. With no arguments, print a usage message to stderr and exit with code 2.
2. Handle names with spaces correctly (test with a file called `my notes.txt`).
3. Print a warning to stderr for missing paths, and exit with code 1 at the end if any path was missing; otherwise 0.
4. Also accept paths from standard input when the only argument is `-` (one path per line), so `find . -name '*.txt' | ./fileinfo.sh -` works.
5. Show runs that demonstrate each requirement, including `echo $?` after each.

## What to hand in

Your script and the output of your test runs.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct output for files, directories and missing paths | 3 |
| Usage message and exit codes (0, 1, 2) | 3 |
| Correct handling of spaces | 2 |
| Reading paths from stdin with - | 2 |
