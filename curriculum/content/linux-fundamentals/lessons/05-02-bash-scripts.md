---
title: Bash scripts
module: 5
position: 2
minutes: 45
objectives:
  - Write and run a Bash script with a shebang and execute permission
  - Use variables, command substitution and script arguments
  - Make decisions with if and test conditions
  - Repeat work with for and while loops, and write functions
  - Make scripts safer with exit codes and set -euo pipefail
skills: [bash-scripting]
sources:
  - title: "GNU Bash Reference Manual"
    url: https://www.gnu.org/software/bash/manual/bash.html
  - title: "GNU Bash Reference Manual: Bash Conditional Expressions"
    url: https://www.gnu.org/software/bash/manual/bash.html#Bash-Conditional-Expressions
  - title: "ShellCheck: a linter for shell scripts"
    url: https://www.shellcheck.net/
---

## Why this matters

Anything you type in the terminal more than twice can be a **script**: a text file of commands that runs them for you, the same way every time. Administrators automate backups, health checks, user set-up and deployments with scripts, and every DevOps job expects you to read and write them. If you did the Python course, you'll recognise the ideas: variables, conditions, loops, functions, just with a different syntax.

## Your first script

Create `hello.sh` (with nano):

```bash
#!/usr/bin/env bash
# A first script: greet the user and show the date
echo "Hello, $USER!"
echo "Today is $(date +%A), $(date +%d.%m.%Y)."
echo "You are in: $(pwd)"
```

Make it executable and run it:

```bash
chmod +x hello.sh
./hello.sh
```

- The first line, the **shebang** (`#!`), says which program runs the script. `#!/usr/bin/env bash` finds Bash wherever it's installed.
- `chmod +x` gives execute permission (module 3).
- `./hello.sh` runs it from the current directory. (Just `hello.sh` wouldn't work, because the current directory isn't in the list of places the shell searches for commands, the `PATH`.)

## Variables

```bash
name="Anna"
count=3
echo "Name: $name, count: $count"
echo "Files: ${count}x"
today=$(date +%F)
echo "Backup file: backup-$today.tar.gz"
```

- Assign with `name=value`, with **no spaces** around `=`.
- Read with `$name`, or `${name}` when letters follow directly.
- `$(command)` runs a command and inserts its output: **command substitution**.
- Always put variables in **double quotes**, `"$name"`, so values containing spaces stay one piece. Single quotes `'…'` prevent expansion: `echo '$name'` prints `$name`.

Some variables are set for you: `$USER`, `$HOME`, `$PWD`, `$HOSTNAME`.

## Arguments

Scripts receive the words typed after their name:

| Variable | Contains |
| --- | --- |
| `$1`, `$2`, … | The first, second, … argument |
| `$#` | The number of arguments |
| `$@` | All arguments (use `"$@"`) |
| `$0` | The script's name |

```bash
#!/usr/bin/env bash
# greet.sh: greet someone; usage: ./greet.sh NAME
if [ $# -eq 0 ]; then
  echo "Usage: $0 NAME"
  exit 1
fi
echo "Hello, $1!"
```

`./greet.sh Ivan` prints `Hello, Ivan!`; without an argument it prints the usage message and stops with exit status 1.

## Conditions

```bash
file="report.txt"
touch "$file"

if [ -f "$file" ]; then
  echo "$file exists"
elif [ -d "$file" ]; then
  echo "$file is a directory"
else
  echo "$file is missing"
fi
```

The spaces inside `[ ]` are required. Common tests:

| Test | True when |
| --- | --- |
| `-f path` / `-d path` / `-e path` | It's a file / a directory / exists at all |
| `-z "$s"` / `-n "$s"` | The string is empty / not empty |
| `"$a" = "$b"` / `"$a" != "$b"` | Strings are equal / different |
| `$x -eq $y`, `-ne`, `-lt`, `-le`, `-gt`, `-ge` | Number comparisons (=, ≠, <, ≤, >, ≥) |
| `! test` | The test is false |

`if` actually checks the **exit status** of a command, so any command works as a condition:

```bash
printf 'INFO ok\nERROR failed\n' > app.log
if grep -q "ERROR" app.log; then
  echo "Errors found!"
fi
```

`grep -q` prints nothing; it just succeeds or fails.

## Loops

```bash
for name in Anna Ivan Olga; do
  echo "Hello, $name"
done

touch a.txt b.txt c.txt
for file in *.txt; do
  echo "Found: $file ($(wc -c < "$file") bytes)"
done

for i in {1..5}; do
  echo "Round $i"
done

count=3
while [ "$count" -gt 0 ]; do
  echo "$count..."
  count=$((count - 1))
done
echo "Go!"
```

- `for x in list` loops over words, file names (wildcards) or a range `{1..5}`.
- `while condition` loops while the condition succeeds.
- `$(( ))` does **arithmetic**: `$((count - 1))`, `$((a * b))`.

To read a file line by line:

```bash
printf 'anna\nivan\n' > users.txt
while read -r user; do
  echo "Creating home for $user"
done < users.txt
```

## Functions

```bash
log() {
  echo "$(date +%T) [$1] $2"
}

log INFO "Backup started"
log ERROR "Disk almost full"
```

Inside a function, `$1`, `$2` are the function's own arguments.

## Safer scripts

By default, Bash keeps going after a command fails, which can turn a small error into a disaster (imagine `cd` failing before `rm`). Start scripts with:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

| Option | Effect |
| --- | --- |
| `-e` | Stop at the first command that fails |
| `-u` | Treat using an unset variable as an error |
| `-o pipefail` | A pipeline fails if any command in it fails |

End your script with a meaningful **exit status**: `exit 0` for success, `exit 1` (or another number) for failure, so other scripts and schedulers can tell what happened.

> [!TIP]
> Check your scripts with **ShellCheck** (`sudo apt install shellcheck`, then `shellcheck myscript.sh`, or paste it at shellcheck.net). It finds common bugs such as missing quotes.

## Example: a disk space check

```bash
#!/usr/bin/env bash
# disk-check.sh: warn when the root filesystem is fuller than a limit
set -euo pipefail

limit=${1:-80}
used=$(df --output=pcent / | tail -1 | tr -dc '0-9')

if [ "$used" -ge "$limit" ]; then
  echo "WARNING: / is ${used}% full (limit ${limit}%)"
  exit 1
fi
echo "OK: / is ${used}% full (limit ${limit}%)"
```

- `${1:-80}` means "the first argument, or 80 if none was given".
- `df --output=pcent /` prints the use percentage of `/`; `tail -1` takes the number line, and `tr -dc '0-9'` deletes everything except digits.
- The exit status tells a scheduler (lesson 4) whether all is well.

## Try it

1. Write `count-files.sh` that takes a directory as an argument and prints how many files and how many subdirectories it contains (hint: `find "$1" -maxdepth 1 -type f | wc -l`). Print a usage message if no argument is given or the directory doesn't exist.
2. Write a script that loops over every `.log` file in a folder and prints its name and number of lines.
3. Add `set -euo pipefail` and run both through ShellCheck if you can.

## Summary

- A script starts with `#!/usr/bin/env bash`, needs `chmod +x`, and runs with `./script.sh`.
- Variables: `name=value`, `"$name"`, `$(command)`; arguments: `$1`, `$#`, `"$@"`.
- `if [ test ]; then … elif … else … fi`; tests for files, strings and numbers; any command's exit status works.
- `for … in …; do … done`, `while …; do … done`, `$(( ))` for arithmetic, `while read -r line` for files.
- Functions group commands; `set -euo pipefail` and exit codes make scripts safer.

## Key terms

- **Shell script:** A text file of commands run by the shell.
- **Shebang:** The first line, `#!`, naming the interpreter that runs the script.
- **Command substitution:** `$(command)`, which inserts a command's output.
- **Positional parameters:** `$1`, `$2`…, the arguments given to a script or function.
- **Exit status:** The number a script or command returns; 0 means success.
