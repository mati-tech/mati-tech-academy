---
title: Loops
module: 2
position: 2
minutes: 30
objectives:
  - Loop over lists, ranges and arguments with for
  - Loop over files with globs safely
  - Read files and command output line by line with while
  - Control loops with break and continue
skills: [bash-scripting]
sources:
  - title: "GNU Bash Manual: Looping constructs"
    url: https://www.gnu.org/software/bash/manual/html_node/Looping-Constructs.html
  - title: "Greg's Wiki: BashPitfalls (looping over ls output)"
    url: https://mywiki.wooledge.org/BashPitfalls
---

## Why this matters

Automation is mostly "do this for every…": every file, every server, every user, every line of a log. Loops make that one script instead of a hundred commands. Bash loops also hide the most common file-name bugs, so it's worth learning the safe patterns.

## for over a list

```bash
for server in web1 web2 db1; do
  echo "checking $server"
done

for i in {1..5}; do echo "round $i"; done            # brace expansion
for (( i = 0; i < 10; i += 2 )); do echo "$i"; done   # C-style
for arg in "$@"; do echo "argument: $arg"; done      # script arguments
```

## for over files: use globs, not ls

```bash
#!/usr/bin/env bash
# file: list-logs.sh
shopt -s nullglob                     # no matches → the loop runs zero times
for f in logs/*.log; do
  lines=$(wc -l < "$f")
  echo "$f: $lines lines"
done
```

```text
logs/app.log: 2 lines
logs/night shift.log: 1 lines
```

- The glob `logs/*.log` is expanded by Bash into file names, each **one** word, even with spaces.
- `shopt -s nullglob` avoids a classic surprise: without it, if nothing matches, the loop runs once with the literal text `logs/*.log`.
- **Never** loop over `$(ls)` or `$(find …)`: their output is split on spaces and newlines, breaking names like `night shift.log`.

For files in subfolders, use `**` with `shopt -s globstar` (`for f in logs/**/*.log`), or `find … -print0` with a `while` loop (below).

## while and until

```bash
count=3
while (( count > 0 )); do
  echo "$count..."
  count=$(( count - 1 ))
done

until ping -c 1 -W 1 db.local > /dev/null 2>&1; do   # wait until a host answers
  echo "waiting for database..."; sleep 5
done
```

Always make sure the condition eventually changes (or add a maximum number of attempts).

## Reading lines

```bash
#!/usr/bin/env bash
# file: users.sh
# Print users with a login shell of bash from a passwd-style file.
while IFS=: read -r user _ uid _ _ home shell; do
  [[ "$shell" == */bash ]] || continue
  echo "$user (uid $uid) home=$home"
done < sample-passwd
```

```text
root (uid 0) home=/root
mati (uid 1000) home=/home/mati
```

`IFS=:` splits each line on colons into the named variables (`_` is a throwaway name). `< sample-passwd` feeds the file to the loop. To read a command's output, use **process substitution**: `while IFS= read -r line; do …; done < <(some_command)`. (Piping into `while` runs the loop in a subshell, so variables set inside are lost after it.)

Files found with `find`, safe for any name:

```bash
while IFS= read -r -d '' f; do
  echo "found: $f"
done < <(find logs -name '*.log' -print0)
```

`-print0` separates names with a zero byte, which can't appear in file names; `read -d ''` reads up to it.

## break and continue

- `continue` skips to the next iteration (as in `users.sh`).
- `break` leaves the loop: `if (( attempts >= 10 )); then break; fi`.

## Common mistakes

- **`for f in $(ls *.txt)`**: breaks on spaces; use `for f in *.txt`.
- **No `nullglob`**, processing a literal `*.log`.
- **Variables lost after `cmd | while …`.**
- **Infinite `while` loops** without a limit.

## Try it

1. Write a loop that renames every `.jpeg` file in the current folder to `.jpg` (hint: `${f%.jpeg}` removes the ending).
2. Count how many lines in `sample-passwd` have the shell `nologin`, using a `while read` loop and a counter.

Possible answers: 1. `shopt -s nullglob; for f in *.jpeg; do mv -n -- "$f" "${f%.jpeg}.jpg"; done` (`-n` refuses to overwrite; `--` protects names starting with `-`). 2. `n=0; while IFS=: read -r _ _ _ _ _ _ shell; do [[ "$shell" == */nologin ]] && n=$(( n + 1 )); done < sample-passwd; echo "$n"` prints 1 for the sample file.

## Summary

- `for` loops over lists, ranges, arguments and globs; never over `ls` output.
- Use `shopt -s nullglob`, and `find -print0` with `read -d ''` for recursive searches.
- `while IFS= read -r` reads lines; `IFS=:` splits fields; `< <(cmd)` keeps variables.
- `break` and `continue` control loops; always ensure loops end.

## Key terms

- **Glob:** A pattern like `*.log` that Bash expands to file names.
- **nullglob:** An option making unmatched globs expand to nothing.
- **IFS:** The internal field separator used to split words and fields.
- **Process substitution:** `<(cmd)`, a command's output used like a file.
- **Subshell:** A child shell whose variable changes don't affect the parent.
