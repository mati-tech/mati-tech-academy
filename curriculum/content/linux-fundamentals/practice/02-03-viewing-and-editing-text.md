---
title: File management and log analysis
kind: lab
submit: [text, file]
points: 15
minutes: 45
---

## Task

Do everything in the terminal. Paste your commands and their output.

### Part 1: organise

1. Create this structure with as few commands as possible:

```text
~/lab2/
  docs/
  images/
  archive/
```

2. Create ten empty files in `~/lab2`: `report1.txt` … `report5.txt` and `photo1.jpg` … `photo5.jpg` (brace expansion helps).
3. Move all `.txt` files into `docs` and all `.jpg` files into `images` using wildcards.
4. Create a compressed archive of `docs` in `archive/docs-backup.tar.gz`, and list its contents.

### Part 2: analyse a log

5. Create `~/lab2/server.log` with nano, containing at least 12 lines in this format (invent the rest):

```text
2026-11-30 09:00:01 INFO user anna logged in
2026-11-30 09:05:13 ERROR database timeout
2026-11-30 09:06:40 WARN disk 85% full
```

6. Use grep and wc to answer:
   - How many lines are in the log?
   - How many ERROR lines are there? Show them with line numbers.
   - Which lines are neither INFO nor WARN?
   - Which lines mention a particular user, ignoring case?

7. Use `find` to list every file in `~/lab2` modified in the last day.

## What to hand in

Your commands and their output for every step.

## How it's graded

| Criterion | Points |
| --- | --- |
| Structure and files created efficiently | 3 |
| Files moved with wildcards | 2 |
| Archive created and listed | 2 |
| Log created with nano | 2 |
| All four grep/wc questions answered with the right commands | 4 |
| find used correctly | 2 |
