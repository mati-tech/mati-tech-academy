---
title: Error handling and strict mode
module: 4
position: 1
minutes: 30
objectives:
  - Explain why scripts continue after errors by default
  - Use set -euo pipefail and understand its limits
  - Handle expected failures explicitly
  - Clean up with trap on exit and on errors
skills: [robust-automation]
sources:
  - title: "GNU Bash Manual: The set builtin"
    url: https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html
  - title: "Greg's Wiki: BashFAQ/105 (set -e caveats)"
    url: https://mywiki.wooledge.org/BashFAQ/105
  - title: "GNU Bash Manual: trap"
    url: https://www.gnu.org/software/bash/manual/html_node/Bourne-Shell-Builtins.html
---

## Why this matters

By default, Bash **keeps going** after a command fails. A backup script whose `cd /backups` fails will happily run the next command in the wrong folder; `rm -rf "$dir/"*` with an empty `$dir` targets the root. Scripts that run unattended must stop at the first unexpected error and clean up after themselves.

## The default behaviour

```bash
#!/usr/bin/env bash
# file: no-strict.sh
cd /folder/that/does/not/exist
echo "still running, now in: $(pwd)"
```

```text
./no-strict.sh: line 3: cd: /folder/that/does/not/exist: No such file or directory
still running, now in: /home/mati/project
```

The failed `cd` didn't stop the script.

## Strict mode

Put this near the top of every script:

```bash
set -euo pipefail
```

- **`-e`** (errexit): exit when a command fails.
- **`-u`** (nounset): treat unset variables as errors (catches typos like `$fiel`).
- **`-o pipefail`**: a pipeline fails if **any** command in it fails, not just the last.

```bash
#!/usr/bin/env bash
# file: strict.sh
set -euo pipefail
echo "step 1"
cat missing-file.txt | wc -l       # cat fails; with pipefail the pipeline fails
echo "never printed"
```

```text
step 1
cat: missing-file.txt: No such file or directory
0
exit code: 1
```

`wc` still printed its count (the pipeline ran), but the script stopped right after it. Without `pipefail`, the pipeline's status would be `wc`'s (success) and the script would continue.

## The limits of set -e

`set -e` is helpful but not perfect. It does **not** trigger for commands in `if` conditions, before `&&` or `||`, or inside some command substitutions in older Bash versions, and functions called in those contexts ignore it entirely. Treat it as a safety net, not a substitute for checking important steps explicitly.

## Expected failures

Some commands "fail" normally: `grep` returns 1 when nothing matches. Handle these deliberately:

```bash
if grep -q "ERROR" app.log; then echo "errors found"; fi       # failure is the "no" branch
count=$(grep -c "ERROR" app.log || true)                        # allow "0 matches"
cd "$backup_dir" || { echo "error: cannot enter $backup_dir" >&2; exit 1; }
: "${BACKUP_DIR:?BACKUP_DIR must be set}"                       # required variable
```

## Cleaning up with trap

`trap` runs a command when the script exits (for any reason) or receives a signal:

```bash
#!/usr/bin/env bash
# file: trap.sh
set -euo pipefail

workdir=$(mktemp -d)
cleanup() {
  rm -rf -- "$workdir"
  echo "temp dir removed" >&2
}
trap cleanup EXIT                                   # always runs
trap 'echo "error on line $LINENO" >&2' ERR         # runs when a command fails

echo "working in a temp dir"
touch "$workdir/data.txt"
false                                               # simulate a failure
echo "never printed"
```

```text
working in a temp dir
error on line 15
temp dir removed
exit code: 1
```

The `EXIT` trap removed the temporary folder even though the script failed; the `ERR` trap reported the line. Use `EXIT` traps to delete temp files, release locks (lesson 5.2), and restore settings. `trap … INT TERM` handles Ctrl+C and `kill`.

## Dangerous patterns to guard

- `rm -rf "$dir/"*` — if `$dir` is empty, this is `rm -rf /*`. With `set -u`, an unset `$dir` stops the script; also check: `[[ -n "$dir" && -d "$dir" ]] || exit 1`, or use `"${dir:?}"`.
- `cd` without checking.
- Overwriting files without checking the new content was produced successfully: write to a temp file, then `mv` it into place.

## Common mistakes

- **No strict mode** in unattended scripts.
- **Relying only on `set -e`** for critical checks.
- **`grep` failures killing the script** when "no match" is normal.
- **Temp files left behind** after errors.

## Try it

1. Add strict mode to a script that runs `count=$(grep -c WARN app.log)` on a log with no warnings. What happens, and how do you fix it?
2. Write a script that creates a temp file, writes the date into it, and removes it on exit even when interrupted with Ctrl+C.

Possible answers: 1. `grep -c` prints 0 but returns 1, so `set -e` exits the script. Fix: `count=$(grep -c WARN app.log || true)`. 2. `set -euo pipefail; tmp=$(mktemp); trap 'rm -f -- "$tmp"' EXIT; date > "$tmp"; sleep 30`. The EXIT trap also runs after Ctrl+C, because Bash exits on the INT signal and then runs it.

## Summary

- Bash continues after failures unless told otherwise.
- `set -euo pipefail` stops on errors, unset variables and failed pipeline parts; it has gaps, so check critical steps yourself.
- Handle expected failures with `if`, `|| true` and `|| { …; exit 1; }`; require variables with `${VAR:?}`.
- `trap … EXIT` cleans up whatever happens; `trap … ERR` reports errors.

## Key terms

- **errexit (set -e):** Exit when a command fails.
- **nounset (set -u):** Error on unset variables.
- **pipefail:** Make a pipeline fail if any part fails.
- **trap:** Run a command on exit or on a signal.
- **Signal:** A notification to a process, such as INT (Ctrl+C) or TERM.
