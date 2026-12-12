---
title: "Arguments, input, output and exit codes"
module: 1
position: 3
minutes: 30
objectives:
  - Use positional arguments, $#, "$@" and default values
  - Read input from the user and from standard input
  - Redirect standard output and standard error
  - Return meaningful exit codes and use && and ||
skills: [bash-scripting]
sources:
  - title: "GNU Bash Manual: Special parameters"
    url: https://www.gnu.org/software/bash/manual/html_node/Special-Parameters.html
  - title: "GNU Bash Manual: Redirections"
    url: https://www.gnu.org/software/bash/manual/html_node/Redirections.html
---

## Why this matters

Good scripts behave like good command-line tools: they take arguments, read from pipes, write results to standard output and errors to standard error, and report success or failure with an exit code. That's what lets them be combined with other tools, scheduled, and used in CI pipelines that stop when something fails.

## Positional arguments

```bash
#!/usr/bin/env bash
# file: greet.sh
echo "Script name: $0"
echo "Number of arguments: $#"
echo "First argument: ${1:-nobody}"     # default if missing
for arg in "$@"; do                     # every argument, each kept whole
  echo "  argument: $arg"
done
```

```text
Script name: ./greet.sh
Number of arguments: 3
First argument: Mati
  argument: Mati
  argument: Moscow office
  argument: 42
```

| Parameter | Meaning |
| --- | --- |
| `$0` | The script's name |
| `$1`, `$2`, … `${10}` | Individual arguments |
| `$#` | Number of arguments |
| `"$@"` | All arguments, each as a separate word (use this) |
| `${1:-default}` | `$1`, or `default` if it's unset or empty |
| `${1:?message}` | `$1`, or stop with an error message |

`"$@"` with quotes keeps `"Moscow office"` as one argument; `$*` or unquoted `$@` would split it.

## Reading input

```bash
read -r -p "Your name: " name        # -r: keep backslashes; -p: prompt
echo "Hello, $name"
```

To process input line by line, from a file or a pipe:

```bash
#!/usr/bin/env bash
# file: number-lines.sh
n=0
while IFS= read -r line; do
  n=$(( n + 1 ))
  printf '%3d  %s\n' "$n" "$line"
done
```

```text
  1  first line
  2    indented line
  3  last line
```

`IFS=` keeps leading spaces; `-r` keeps backslashes. This pattern (`while IFS= read -r line`) is the safe way to read lines. The script reads standard input, so it works with pipes (`cat file | ./number-lines.sh`) and redirection (`./number-lines.sh < file`).

## Standard streams and redirection

Every program has three streams: **stdin** (0), **stdout** (1) and **stderr** (2).

| Syntax | Effect |
| --- | --- |
| `cmd > out.txt` | stdout to a file (overwrite) |
| `cmd >> out.txt` | stdout appended |
| `cmd 2> errors.txt` | stderr to a file |
| `cmd > all.txt 2>&1` | both to one file (order matters) |
| `cmd &> all.txt` | both (Bash shortcut) |
| `cmd < in.txt` | stdin from a file |
| `cmd1 \| cmd2` | stdout of cmd1 to stdin of cmd2 |
| `cmd > /dev/null` | discard output |

Write **results to stdout** and **messages and errors to stderr** (`echo "error: …" >&2`), so piping your script's output into another tool doesn't mix in error messages.

## Exit codes

Every command returns an **exit code**: **0 for success**, 1–255 for failure. `$?` holds the last one. Your script returns the code of its last command, or what you pass to `exit`:

```bash
#!/usr/bin/env bash
# file: check-file.sh
file="${1:?usage: check-file.sh FILE}"
if [[ -r "$file" ]]; then
  echo "$file is readable"
  exit 0
else
  echo "error: cannot read $file" >&2
  exit 2
fi
```

```text
check-file.sh is readable
exit code: 0
error: cannot read missing.txt
exit code: 2
./check-file.sh: line 3: 1: usage: check-file.sh FILE
exit code: 1
```

(`${1:?…}` stopped the last run with exit code 1 and a message.) Chain commands with:

- `cmd1 && cmd2` — run cmd2 only if cmd1 succeeded;
- `cmd1 || cmd2` — run cmd2 only if cmd1 failed: `mkdir -p backup || exit 1`.

## Common mistakes

- **`$*` or unquoted `$@`**, splitting arguments with spaces.
- **Errors printed to stdout**, polluting pipelines.
- **Scripts that always exit 0**, so cron and CI never notice failures.
- **`read` without `-r`**, mangling backslashes.

## Try it

1. Write `sum.sh` that adds all its integer arguments and prints the total; with no arguments it prints a usage message to stderr and exits with code 1.
2. What's the difference between `./script.sh > log.txt 2>&1` and `./script.sh 2>&1 > log.txt`?

Possible answers: 1. `if (( $# == 0 )); then echo "usage: sum.sh N..." >&2; exit 1; fi; total=0; for n in "$@"; do total=$(( total + n )); done; echo "$total"`. 2. The first sends both stdout and stderr to the file. The second first points stderr at the terminal (where stdout was at that moment), then redirects stdout to the file, so errors still appear on screen.

## Summary

- `$1`…, `$#` and `"$@"` give arguments; `${1:-default}` and `${1:?msg}` handle missing ones.
- `read -r` reads input; `while IFS= read -r line` processes lines from stdin.
- Redirect with `>`, `>>`, `2>`, `2>&1`, `<` and `|`; results to stdout, errors to stderr.
- Exit 0 for success, non-zero for failure; chain with `&&` and `||`.

## Key terms

- **Positional parameter:** An argument referenced as `$1`, `$2`, …
- **Standard input/output/error:** The three default streams of a process.
- **Redirection:** Connecting a stream to a file or another stream.
- **Pipe:** Connecting one command's output to another's input.
- **Exit code:** A number reporting success (0) or failure.
