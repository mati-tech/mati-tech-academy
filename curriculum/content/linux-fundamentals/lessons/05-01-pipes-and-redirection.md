---
title: Pipes and redirection
module: 5
position: 1
minutes: 25
objectives:
  - Send output to files with > and >>, and read input from files with <
  - Separate normal output from errors with 2> and 2>&1
  - Combine commands with pipes and tools such as sort, uniq, cut and wc
  - Chain commands with &&, || and ;
skills: [bash-scripting]
sources:
  - title: "GNU Bash Reference Manual: Redirections"
    url: https://www.gnu.org/software/bash/manual/bash.html#Redirections
  - title: "GNU Bash Reference Manual: Pipelines"
    url: https://www.gnu.org/software/bash/manual/bash.html#Pipelines
  - title: "GNU Coreutils manual"
    url: https://www.gnu.org/software/coreutils/manual/coreutils.html
---

## Why this matters

The Unix idea is to have many small tools that each do one job well, and to connect them. With **pipes** and **redirection**, a one-line command can answer questions like "which ten IP addresses made the most requests to the website today?" These combinations are also the building blocks of shell scripts.

## Three streams

Every command has three standard streams:

| Stream | Number | Normally |
| --- | --- | --- |
| **stdin** (standard input) | 0 | The keyboard |
| **stdout** (standard output) | 1 | The terminal |
| **stderr** (standard error) | 2 | The terminal, for error messages |

Redirection connects these streams to files or to other commands instead.

## Output to files

```bash
echo "first line" > notes.txt
echo "second line" >> notes.txt
cat notes.txt
ls -l /etc > etc-listing.txt
wc -l etc-listing.txt
```

- `>` writes stdout to a file, **replacing** its contents (creating it if needed).
- `>>` **appends** to the end of the file.

> [!WARNING]
> `>` empties the file before the command even runs. `sort data.txt > data.txt` leaves you with an empty file. Write to a new file instead.

## Errors

Error messages go to stderr, so `>` doesn't capture them:

```bash
ls /etc /nonexistent > out.txt 2> errors.txt || true
cat errors.txt
ls /etc /nonexistent > all.txt 2>&1 || true
find / -name "hosts" 2>/dev/null | head -3
```

- `2> file` sends errors to a file.
- `2>&1` sends errors to the same place as normal output (put it **after** the `>`).
- `2>/dev/null` throws errors away, for example the "Permission denied" lines from `find`.

## Input from files

`<` makes a command read stdin from a file:

```bash
printf 'banana\napple\ncherry\n' > fruit.txt
sort < fruit.txt
```

Most commands also accept a file name as an argument (`sort fruit.txt`), so `<` is needed less often.

## Pipes

A **pipe** `|` sends one command's stdout into the next command's stdin:

```bash
ls /usr/bin | wc -l
ps aux | grep -c bash
cat /etc/passwd | cut -d: -f1 | sort | head -5
```

Useful tools to combine:

| Tool | Does | Example |
| --- | --- | --- |
| `sort` | Sorts lines (`-n` numbers, `-r` reverse) | `sort -n` |
| `uniq` | Removes **adjacent** duplicate lines (`-c` counts them); sort first | `uniq -c` |
| `cut` | Cuts out fields (`-d` delimiter, `-f` field numbers) | `cut -d: -f1` |
| `head` / `tail` | First / last lines | `head -10` |
| `wc -l` | Counts lines | |
| `grep` | Keeps matching lines | |
| `tr` | Translates characters | `tr a-z A-Z` |
| `tee` | Writes to a file **and** passes the data on | `tee copy.txt` |

## Example: top visitors of a website

A web server's access log has one line per request, starting with the visitor's IP address:

```bash
printf '203.0.113.5 GET /\n198.51.100.7 GET /shop\n203.0.113.5 GET /about\n192.0.2.44 GET /\n203.0.113.5 GET /shop\n198.51.100.7 GET /\n' > access.log
cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -3
```

```text
      3 203.0.113.5
      2 198.51.100.7
      1 192.0.2.44
```

Read it left to right: take the first field (the IP address), sort so equal addresses are together, count each group, sort by count from highest, keep the top three. Each tool does one simple job.

## Chaining commands

- `;` runs the next command **always**: `cd /tmp; ls`
- `&&` runs it only if the previous one **succeeded**: `mkdir backup && cp notes.txt backup/`
- `||` runs it only if the previous one **failed**: `grep -q error app.log || echo "No errors"`

Every command finishes with an **exit status**: 0 means success, anything else means failure. `echo $?` shows the last command's exit status. `&&` and `||` use it.

```bash
mkdir -p backup && cp /etc/hostname backup/ && echo "Backup done"
ls /nonexistent 2>/dev/null || echo "That folder doesn't exist"
true; echo "exit status: $?"
```

## Try it

1. Save the list of files in `/etc` to `etc.txt`, then append the date to the end of it.
2. Count how many users in `/etc/passwd` use `/bin/bash` as their shell, with one pipeline.
3. Show the five largest files in `/var/log` (hint: `ls -S /var/log | head -5`, or `du -a /var/log 2>/dev/null | sort -rn | head -5`).
4. Write a one-line command that creates a folder `reports` and, only if that worked, prints "ready".

## Summary

- Commands have stdin (0), stdout (1) and stderr (2).
- `>` replaces a file, `>>` appends, `<` reads from a file; `2>` redirects errors; `2>&1` merges them; `2>/dev/null` discards them.
- `|` passes one command's output to the next; combine `sort`, `uniq -c`, `cut`, `head`, `wc -l`, `grep`, `tee`.
- `;` always continues, `&&` continues on success, `||` on failure; `$?` holds the exit status.

## Key terms

- **stdout / stderr:** A command's normal output and error output.
- **Redirection:** Sending a stream to or from a file.
- **Pipe:** Connecting one command's output to another's input with `|`.
- **Exit status:** A number a command returns: 0 for success, other values for failure.
- **/dev/null:** A special file that discards everything written to it.
