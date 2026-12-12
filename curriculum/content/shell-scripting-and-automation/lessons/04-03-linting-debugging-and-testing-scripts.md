---
title: "Linting, debugging and testing scripts"
module: 4
position: 3
minutes: 30
objectives:
  - Find bugs automatically with ShellCheck
  - Trace a script's execution with bash -x
  - Write automated tests for scripts and functions
  - Run checks in CI
skills: [robust-automation]
sources:
  - title: "ShellCheck wiki"
    url: https://www.shellcheck.net/wiki/
  - title: "bats-core documentation"
    url: https://bats-core.readthedocs.io/
  - title: "GNU Bash Manual: The set builtin (-x)"
    url: https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html
---

## Why this matters

Shell scripts fail in quiet, surprising ways: a missing quote that only matters for one file name, a variable typo, a test that's always true. Automated tools catch most of these before they reach a server, and tests let you change a script without fear. A few minutes of setup pays back the first time it prevents a bad deletion.

## ShellCheck

ShellCheck is a linter that knows hundreds of shell pitfalls. Run it on every script:

```bash
shellcheck backup.sh
```

For a line like `cp $file /backup/` it reports something like:

```text
In backup.sh line 5:
cp $file /backup/
   ^---^ SC2086 (info): Double quote to prevent globbing and word splitting.
```

Every warning has a code (SC2086) with a wiki page explaining it. Common ones: SC2086 (unquoted variable), SC2045 (looping over `ls`), SC2164 (`cd` without `|| exit`), SC2155 (`local x=$(cmd)` hides the command's exit code). Fix the cause rather than silencing warnings; when a warning is truly a false alarm, add a comment like `# shellcheck disable=SC2086` on the line above, with a reason. Editors such as VS Code show ShellCheck warnings as you type.

## Tracing with bash -x

`bash -x script.sh` (or `set -x` inside a script, `set +x` to stop) prints each command **after expansion**, prefixed with `+`:

```bash
#!/usr/bin/env bash
# file: trace.sh
set -euo pipefail
name="night shift.log"
lines=$(printf 'a\nb\n' | wc -l)
if (( lines > 1 )); then
  echo "processing $name ($lines lines)"
fi
```

```text
+ set -euo pipefail
+ name='night shift.log'
++ printf 'a\nb\n'
++ wc -l
+ lines=2
+ ((  lines > 1  ))
+ echo 'processing night shift.log (2 lines)'
processing night shift.log (2 lines)
```

You see the real values each command received, which is often enough to spot a bug such as a variable split into two words. `PS4='+ ${BASH_SOURCE}:${LINENO}: '` adds file names and line numbers to the trace. Be careful: traces print variable values, so don't enable them where secrets are handled.

## Testing scripts

Write logic as **functions** and test them, and test the whole script's behaviour (exit codes and output). **bats-core** is a popular test framework for Bash:

```bash
# test/cleanup.bats
setup() { dir=$(mktemp -d); touch -d '20 days ago' "$dir/old.log"; touch "$dir/new.log"; }
teardown() { rm -rf -- "$dir"; }

@test "dry run changes nothing" {
  run ./cleanup-logs.sh -n "$dir"
  [ "$status" -eq 0 ]
  [ -f "$dir/old.log" ]
}

@test "compresses only old logs" {
  run ./cleanup-logs.sh "$dir"
  [ -f "$dir/old.log.gz" ]
  [ -f "$dir/new.log" ]
}
```

Run with `bats test/`. Without a framework, a small test script works too:

```bash
#!/usr/bin/env bash
# file: test-slugify.sh
set -uo pipefail

slugify() {                       # the function under test
  local s="${1,,}"                # lowercase
  s="${s//[^a-z0-9]/-}"          # anything else becomes -
  while [[ "$s" == *--* ]]; do s="${s//--/-}"; done
  s="${s#-}"; s="${s%-}"          # trim leading/trailing -
  printf '%s\n' "$s"
}

failures=0
check() {                         # check INPUT EXPECTED
  local got; got=$(slugify "$1")
  if [[ "$got" == "$2" ]]; then echo "ok   '$1' -> '$got'"
  else echo "FAIL '$1' -> '$got' (expected '$2')"; failures=$(( failures + 1 )); fi
}

check "Hello World"           "hello-world"
check "  Night  Shift.LOG "   "night-shift-log"
check "2026/12 report!"       "2026-12-report"
check "---"                   ""
exit $(( failures > 0 ))
```

```text
ok   'Hello World' -> 'hello-world'
ok   '  Night  Shift.LOG ' -> 'night-shift-log'
ok   '2026/12 report!' -> '2026-12-report'
ok   '---' -> ''
exit code: 0
```

## Checks in CI

In a repository, run the checks on every push, for example in GitHub Actions:

```yaml
name: scripts
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y shellcheck bats
      - run: shellcheck scripts/*.sh
      - run: bats test/
```

## Common mistakes

- **Never running ShellCheck.**
- **Silencing warnings** without understanding them.
- **Leaving `set -x` on** in production scripts that handle secrets.
- **Testing only by running the script once by hand.**

## Try it

1. Which ShellCheck warning would you expect for `for f in $(ls *.txt); do …`? Rewrite the loop.
2. Add a test case to `test-slugify.sh` for `"Café au lait"`. What does the function return, and is that acceptable?

Possible answers: 1. SC2045 (iterating over `ls` output is fragile); write `for f in *.txt; do …` (with `shopt -s nullglob`). 2. With a UTF-8 locale, `${1,,}` lowercases to `café au lait`, then `é` isn't in `a-z0-9`, so the result is `caf-au-lait`. Whether that's acceptable depends on the use; for URLs it's usually fine, or you could transliterate accents first (for example with `iconv -t ascii//TRANSLIT`).

## Summary

- ShellCheck catches common bugs; fix causes, document rare exceptions.
- `bash -x` traces expanded commands; avoid it around secrets.
- Test functions and whole-script behaviour with bats or a small test script.
- Run linting and tests automatically in CI.

## Key terms

- **Linter:** A tool that analyses code for likely bugs and bad style.
- **Trace:** Printing each command as it runs (`set -x`).
- **Test case:** One input and its expected result.
- **bats:** The Bash Automated Testing System.
