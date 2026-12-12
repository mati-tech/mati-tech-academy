---
title: "Options, usage messages and logging"
module: 4
position: 2
minutes: 30
objectives:
  - Parse short options with getopts
  - Write a usage message and validate input
  - Add a dry-run mode and confirmation for risky actions
  - Log to stderr, files and the system journal
skills: [robust-automation, bash-scripting]
sources:
  - title: "GNU Bash Manual: getopts"
    url: https://www.gnu.org/software/bash/manual/html_node/Bourne-Shell-Builtins.html#index-getopts
  - title: "Command Line Interface Guidelines"
    url: https://clig.dev/
  - title: "logger(1) manual page"
    url: https://man7.org/linux/man-pages/man1/logger.1.html
---

## Why this matters

A script that only its author can run, by remembering the right order of arguments, isn't automation: it's a trap. Good scripts behave like real tools: `-h` explains them, options have sensible defaults, bad input gets a clear error, risky actions can be previewed, and every run leaves a log you can check later.

## A script skeleton

```bash
#!/usr/bin/env bash
# file: cleanup-logs.sh
# Compress or delete old log files.
set -euo pipefail

usage() {
  cat <<EOF2
Usage: $(basename "$0") [-d DAYS] [-x] [-n] [-v] DIRECTORY

Compress log files older than DAYS (default 7) in DIRECTORY.

Options:
  -d DAYS   age in days (default: 7)
  -x        delete instead of compressing
  -n        dry run: show what would happen, change nothing
  -v        verbose output
  -h        show this help
EOF2
}

log() { printf '%s %s\n' "$(date '+%F %T')" "$*" >&2; }
die() { log "ERROR: $*"; exit 1; }

days=7 delete=false dry_run=false verbose=false

while getopts ":d:xnvh" opt; do
  case "$opt" in
    d) days="$OPTARG" ;;
    x) delete=true ;;
    n) dry_run=true ;;
    v) verbose=true ;;
    h) usage; exit 0 ;;
    :) die "option -$OPTARG needs a value" ;;
    \?) die "unknown option -$OPTARG (see -h)" ;;
  esac
done
shift $(( OPTIND - 1 ))                       # remove the options, leaving DIRECTORY

(( $# == 1 )) || { usage >&2; exit 2; }
dir="$1"
[[ -d "$dir" ]] || die "not a directory: $dir"
[[ "$days" =~ ^[0-9]+$ ]] || die "DAYS must be a whole number, got: $days"

count=0
while IFS= read -r -d '' file; do
  count=$(( count + 1 ))
  if $dry_run; then
    log "would $($delete && echo delete || echo compress): $file"
  elif $delete; then
    rm -- "$file"; $verbose && log "deleted $file"
  else
    gzip -- "$file"; $verbose && log "compressed $file"
  fi
done < <(find "$dir" -type f -name '*.log' -mtime +"$days" -print0)

log "done: $count file(s) $($dry_run && echo matched || echo processed)"
```

Try it on sample files with old dates (`touch -d` sets the modification time):

```text
$ ./cleanup-logs.sh -n logs
2026-12-12 12:00:00 would compress: logs/old.log
2026-12-12 12:00:00 would compress: logs/older.log
2026-12-12 12:00:00 done: 2 file(s) matched
$ ./cleanup-logs.sh -v -d 10 logs
2026-12-12 12:00:00 compressed logs/old.log
2026-12-12 12:00:00 compressed logs/older.log
2026-12-12 12:00:00 done: 2 file(s) processed
old.log.gz
older.log.gz
today.log
$ ./cleanup-logs.sh -d ten logs
2026-12-12 12:00:00 ERROR: DAYS must be a whole number, got: ten
(exit code 1)
$ ./cleanup-logs.sh -q logs
2026-12-12 12:00:00 ERROR: unknown option -q (see -h)
(exit code 1)
```

(Times replaced with a fixed value; the order of files from `find` can differ on your system.)

How it works:

- `getopts ":d:xnvh" opt` reads short options; a colon after a letter (`d:`) means it takes a value in `$OPTARG`; the leading `:` lets the script report errors itself (`:` for a missing value, `\?` for an unknown option).
- `shift $(( OPTIND - 1 ))` drops the processed options, so `$1` is the first positional argument.
- **Validate everything**: number of arguments, that the directory exists, that DAYS is a number.
- **Exit codes**: 0 for success and non-zero for failure; many tools use 2 for a wrong number of arguments, as here, and 1 for other errors.
- The `<<EOF2 … EOF2` block is a **here document**: multi-line text passed as input (the delimiter name is arbitrary).

`getopts` handles only short options (`-v`). For long options (`--verbose`) you can loop over arguments with `case`, or use Python's `argparse` for complex interfaces (lesson 6.1).

## Dry runs and confirmation

For anything destructive, offer **`-n` (dry run)** and make it easy to test. For interactive use, you can also ask for confirmation:

```bash
read -r -p "Delete $count files? [y/N] " answer
[[ "$answer" == [yY] ]] || die "aborted"
```

Never require a prompt in scripts meant for cron: add a `-y`/`--yes` option instead.

## Logging

- **Messages to stderr** with a timestamp (the `log` function above), results to stdout.
- **To a file:** `exec >> /var/log/cleanup.log 2>&1` near the top sends everything that follows to the file; or `./script.sh 2>&1 | tee -a run.log` to see and save it.
- **To the system journal:** `logger -t cleanup-logs "compressed 12 files"`, then read it with `journalctl -t cleanup-logs`.
- Include what was done, how many items, and errors. **Never log passwords or tokens.**

## Common mistakes

- **No `-h` and no validation**, so wrong input causes damage.
- **Forgetting `shift $(( OPTIND - 1 ))`.**
- **Destructive scripts without a dry run.**
- **Interactive prompts in unattended scripts.**

## Try it

1. Add an option `-p PATTERN` (default `*.log`) to `cleanup-logs.sh` and use it in the `find` command.
2. What does the script do with `./cleanup-logs.sh logs extra`? Why is that good?

Possible answers: 1. Add `pattern='*.log'`, `p:` to the getopts string, `p) pattern="$OPTARG" ;;`, and use `-name "$pattern"` in `find`. 2. It prints the usage message and exits with code 2, because exactly one directory is expected. Refusing unexpected input avoids doing something the user didn't mean.

## Summary

- Parse options with `getopts`, then `shift $(( OPTIND - 1 ))`; validate all input.
- Provide `-h` with a usage message, exit codes 0/1/2, and a dry-run mode for risky actions.
- Log with timestamps to stderr, files or the journal; never log secrets.

## Key terms

- **Option:** A flag such as `-v` or `-d 7` that changes a command's behaviour.
- **getopts:** Bash's built-in option parser.
- **Usage message:** Help text describing how to call a command.
- **Here document:** Multi-line input written inline in a script.
- **Dry run:** A mode that shows what would happen without doing it.
