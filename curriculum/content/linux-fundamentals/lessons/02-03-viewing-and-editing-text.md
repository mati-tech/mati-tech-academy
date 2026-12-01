---
title: Viewing and editing text
module: 2
position: 3
minutes: 30
objectives:
  - View files with cat, less, head and tail, and follow a log with tail -f
  - Search text with grep, including recursive and case-insensitive searches
  - Count lines and words with wc
  - Edit files in the terminal with nano, and survive vim
skills: [linux-shell-files]
sources:
  - title: "man7.org: grep(1)"
    url: https://man7.org/linux/man-pages/man1/grep.1.html
  - title: "man7.org: less(1)"
    url: https://man7.org/linux/man-pages/man1/less.1.html
  - title: "GNU nano documentation"
    url: https://www.nano-editor.org/docs.php
---

## Why this matters

Linux is configured with plain-text files and reports problems in plain-text logs. Reading, searching and editing text in the terminal is therefore an everyday skill: finding the error in a 100,000-line log, checking a setting, fixing a configuration file on a server with no graphical editor.

## Viewing files

```bash
printf 'line %s\n' $(seq 1 30) > numbers.txt
cat numbers.txt | head -3
head -5 numbers.txt
tail -5 numbers.txt
tail -n 2 numbers.txt
```

| Command | Shows |
| --- | --- |
| `cat file` | The whole file at once (good for short files) |
| `less file` | One screen at a time, with scrolling and search (the same keys as `man`: Space, `/word`, `n`, `q`) |
| `head file` | The first 10 lines (`-n 5` or `-5` for five) |
| `tail file` | The last 10 lines |
| `tail -f file` | The end of the file, **following** new lines as they're written; stop with Ctrl + C |

`tail -f /var/log/syslog` (or another log) is how administrators watch a service live while they test it.

## Searching with grep

`grep` prints the lines that contain a pattern:

```bash
printf 'INFO server started\nERROR disk full\nWARN slow response\nerror: connection reset\nINFO done\n' > app.log
grep ERROR app.log
grep -i error app.log
grep -c -i error app.log
grep -n WARN app.log
grep -v INFO app.log
```

| Option | Means |
| --- | --- |
| `-i` | Ignore upper and lower case |
| `-n` | Show line numbers |
| `-c` | Count matching lines instead of printing them |
| `-v` | Invert: lines that **don't** match |
| `-r` | Search all files in a directory, recursively |
| `-w` | Match whole words only |

Search a whole folder:

```bash
mkdir -p site && echo '<title>Home</title>' > site/index.html && echo '<title>About</title>' > site/about.html
grep -rn "<title>" site/
```

The pattern is actually a **regular expression**, so some characters have special meanings: `^` is the start of a line, `$` the end, `.` any character. `grep "^ERROR" app.log` finds lines that **start** with ERROR. Quote patterns that contain spaces or special characters.

## Counting with wc

```bash
printf 'one two\nthree\n' > words.txt
wc words.txt
wc -l words.txt
```

`wc` prints lines, words and bytes; `-l` gives just the line count.

## Editing with nano

**nano** is a simple editor that runs in the terminal and is installed on most distributions:

```bash
nano notes.txt
```

Type to edit. The commands are listed at the bottom of the screen, where `^` means Ctrl:

| Keys | Does |
| --- | --- |
| **Ctrl + O**, then Enter | Save ("write Out") |
| **Ctrl + X** | Exit (asks to save if there are changes) |
| **Ctrl + W** | Search ("Where is") |
| **Ctrl + K** / **Ctrl + U** | Cut a line / paste it |
| **Ctrl + G** | Help |

To edit a system file you need administrator rights: `sudo nano /etc/hosts` (module 3).

## Surviving vim

Many servers open **vim** (or `vi`) by default, for example when Git asks for a commit message. vim has **modes**, which confuses beginners:

- It starts in **normal mode**, where keys are commands, not text.
- Press **i** to enter **insert mode** and type.
- Press **Esc** to return to normal mode.
- Type **`:wq`** and Enter to save and quit, or **`:q!`** and Enter to quit **without** saving.

That's enough to escape. Many professionals use vim every day, and it's worth learning later.

## Example: investigating a problem

A website is failing. On the server:

```bash
printf '2026-11-30 10:01 GET /index.html 200\n2026-11-30 10:02 GET /shop 500\n2026-11-30 10:03 GET /shop 500\n2026-11-30 10:04 GET /about 200\n' > access.log
grep -c " 500" access.log
grep " 500" access.log | tail -5
```

Two requests to `/shop` failed with status 500 (a server error, from the HTTP lesson in Web Foundations): now you know which page to investigate.

## Try it

1. Create a file with nano containing five lines about your week, save it, and display it with `cat`.
2. Use `grep -n` to find one word in it, and `grep -v` to show the other lines.
3. Open a long file (for example `/etc/services`) in `less`, search for `ssh`, and quit.
4. Count the lines of `/etc/passwd` with `wc -l`. (Each line is one user account; module 3.)

## Summary

- `cat` for short files, `less` to scroll and search, `head`/`tail` for the start/end, `tail -f` to follow a log.
- `grep pattern file` finds matching lines; `-i`, `-n`, `-c`, `-v`, `-r` and `-w` adjust it.
- `wc -l` counts lines.
- nano: Ctrl + O to save, Ctrl + X to exit.
- vim: `i` to type, Esc, `:wq` to save and quit, `:q!` to quit without saving.

## Key terms

- **less:** A viewer for reading long files one screen at a time.
- **tail -f:** Following a file as new lines are added, used to watch logs.
- **grep:** A command that prints lines matching a pattern.
- **Regular expression:** A pattern language for matching text, used by grep.
- **nano / vim:** Text editors that run in the terminal.
