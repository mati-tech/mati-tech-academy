---
title: Conditions and tests
module: 2
position: 1
minutes: 30
objectives:
  - Write if, elif and else blocks
  - Test strings, numbers and files with [[ ]] and (( ))
  - Use a command's exit code as a condition
  - Choose between many options with case
skills: [bash-scripting]
sources:
  - title: "GNU Bash Manual: Conditional constructs"
    url: https://www.gnu.org/software/bash/manual/html_node/Conditional-Constructs.html
  - title: "GNU Bash Manual: Bash conditional expressions"
    url: https://www.gnu.org/software/bash/manual/html_node/Bash-Conditional-Expressions.html
---

## Why this matters

Scripts must react to the situation: does the backup folder exist? Is the disk nearly full? Did the download succeed? Which command did the user ask for? Conditions in Bash look different from other languages, because they're built on exit codes, and a few rules avoid the usual surprises.

## if runs a command

In Bash, `if` runs a **command** and checks its **exit code**: 0 means true.

```bash
if grep -q "ERROR" app.log; then
  echo "errors found"
fi
```

`grep -q` prints nothing and returns 0 if it finds a match. Any command works: `if ping -c 1 -W 2 example.com > /dev/null; then …`.

## Tests with [[ ]]

`[[ … ]]` is a command that evaluates a test:

| Test | True when |
| --- | --- |
| `[[ -e path ]]` | path exists |
| `[[ -f path ]]` / `[[ -d path ]]` | regular file / directory |
| `[[ -r path ]]`, `-w`, `-x` | readable, writable, executable |
| `[[ -s path ]]` | file exists and isn't empty |
| `[[ -z "$s" ]]` / `[[ -n "$s" ]]` | string empty / not empty |
| `[[ "$a" == "$b" ]]`, `!=` | strings equal / different |
| `[[ "$s" == *.log ]]` | glob pattern match (right side unquoted) |
| `[[ "$s" =~ ^[0-9]+$ ]]` | regular expression match |
| `[[ cond1 && cond2 ]]`, `\|\|`, `!` | and, or, not |

For **numbers**, use arithmetic `(( ))`: `(( count > 10 ))`, `(( a == b ))`, `(( n % 2 == 0 ))`. (Inside `[[ ]]`, numbers need `-gt`, `-lt`, `-eq`…; `>` compares strings alphabetically, a classic bug.)

You'll also see the older `[ … ]` (the `test` command), which works in any POSIX shell but has more pitfalls; prefer `[[ ]]` in Bash scripts.

## if, elif, else

```bash
#!/usr/bin/env bash
# file: classify.sh
value="${1:?usage: classify.sh VALUE}"

if [[ -d "$value" ]]; then
  echo "$value is a directory"
elif [[ -f "$value" ]]; then
  echo "$value is a file of $(wc -c < "$value") bytes"
elif [[ "$value" =~ ^-?[0-9]+$ ]]; then
  if (( value % 2 == 0 )); then
    echo "$value is an even number"
  else
    echo "$value is an odd number"
  fi
else
  echo "$value is something else"
fi
```

```text
logs is a directory
classify.sh is a file of 419 bytes
42 is an even number
-7 is an odd number
hello is something else
```

## case

`case` matches a value against patterns, ideal for commands and options:

```bash
#!/usr/bin/env bash
# file: service.sh
case "${1:-}" in
  start)         echo "Starting..." ;;
  stop)          echo "Stopping..." ;;
  restart|reload) echo "Restarting..." ;;
  *.conf)        echo "Using config file $1" ;;
  "")            echo "usage: service.sh start|stop|restart|FILE.conf" >&2; exit 1 ;;
  *)             echo "unknown command: $1" >&2; exit 1 ;;
esac
```

```text
Starting...
Restarting...
Using config file app.conf
unknown command: fly
(exit code 1)
```

Each branch ends with `;;`; `|` separates alternatives; `*` catches everything else.

## Common mistakes

- **Missing spaces**: `[[-f file]]` or `if [[ $a==$b ]]` don't work; spaces around `[[`, `]]` and operators are required.
- **`>` inside `[[ ]]` for numbers**: `[[ 10 > 9 ]]` is false (string comparison: "1" < "9"). Use `(( 10 > 9 ))`.
- **Quoting the pattern** in `[[ $s == "*.log" ]]` makes it a literal string.
- **Forgetting `fi` or `esac`.**

## Try it

1. Write a check that prints "low disk" if the use percentage in a variable `pct` is 90 or more.
2. What does `[[ "abc" == a* ]] && echo yes` print? And `[[ "abc" == "a*" ]] && echo yes`?

Possible answers: 1. `if (( pct >= 90 )); then echo "low disk"; fi`. 2. The first prints `yes` (glob match); the second prints nothing (quoted, it's the literal string `a*`).

## Summary

- `if` runs a command and treats exit code 0 as true.
- `[[ ]]` tests files, strings, patterns and regexes; `(( ))` compares numbers.
- Use `elif`/`else` for alternatives and `case` for matching many patterns.
- Mind the spaces, and don't compare numbers with `>` inside `[[ ]]`.

## Key terms

- **Condition:** A command whose exit status decides a branch.
- **Test operator:** An option such as `-f` or `-z` used in `[[ ]]`.
- **Arithmetic evaluation:** `(( ))`, for integer comparisons and maths.
- **case statement:** Pattern-based branching.
