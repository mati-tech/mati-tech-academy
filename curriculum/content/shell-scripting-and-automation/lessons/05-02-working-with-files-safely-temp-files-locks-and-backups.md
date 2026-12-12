---
title: "Working with files safely: temp files, locks and backups"
module: 5
position: 2
minutes: 30
objectives:
  - Create and clean up temporary files and folders safely
  - Replace files atomically so readers never see half-written data
  - Prevent overlapping runs with flock
  - Create timestamped backups and keep only the newest ones
skills: [robust-automation]
sources:
  - title: "mktemp(1) manual page"
    url: https://man7.org/linux/man-pages/man1/mktemp.1.html
  - title: "flock(1) manual page"
    url: https://man7.org/linux/man-pages/man1/flock.1.html
  - title: "GNU tar manual"
    url: https://www.gnu.org/software/tar/manual/tar.html
---

## Why this matters

Automation touches real files, often important ones. A script that writes a config file and crashes halfway leaves a broken config; two copies of a backup job running at once corrupt each other's archives; predictable temp file names in shared folders can be abused by other users; backups that are never rotated fill the disk. A few standard techniques avoid all of this.

## Temporary files

```bash
tmpfile=$(mktemp)                       # e.g. /tmp/tmp.k3J9xQ2a, readable only by you
tmpdir=$(mktemp -d)
trap 'rm -rf -- "$tmpfile" "$tmpdir"' EXIT
```

- `mktemp` creates a file with a random name and safe permissions; never use fixed names like `/tmp/data.txt`, which other users could create first or guess.
- The `EXIT` trap (lesson 4.1) removes them whatever happens.

## Atomic replacement

Readers (a web server, another script) should see either the old file or the new one, never half of each. Write to a temporary file **in the same folder**, check it, then **rename** it: a rename within one file system is atomic.

```bash
#!/usr/bin/env bash
# file: update-config.sh
set -euo pipefail
target="app.conf"
tmp=$(mktemp "${target}.XXXXXX")        # same folder as the target
trap 'rm -f -- "$tmp"' EXIT

{
  echo "# generated $(date +%F)"
  echo "port=9090"
  echo "workers=4"
} > "$tmp"

grep -q '^port=[0-9]\+$' "$tmp" || { echo "validation failed" >&2; exit 1; }
chmod 644 "$tmp"
mv -f -- "$tmp" "$target"               # atomic: readers see old or new, never half
echo "updated $target:"; cat "$target"
```

```text
updated app.conf:
# generated 2026-12-12
port=9090
workers=4
```

## Locks: one run at a time

`flock` takes a lock on a file; a second copy either waits or gives up:

```bash
#!/usr/bin/env bash
# file: job.sh
set -euo pipefail
exec 9> "${LOCKFILE:-./job.lock}"       # open the lock file on descriptor 9
if ! flock -n 9; then                   # -n: don't wait
  echo "another run is in progress, exiting" >&2
  exit 0
fi
echo "run $1 started"
sleep 2
echo "run $1 finished"
```

```text
run A started
another run is in progress, exiting
run A finished
```

The lock is released automatically when the script exits (even if it crashes), unlike "lock files" created with `touch` and removed at the end, which are left behind after a crash. From cron you can also wrap any command: `flock -n /tmp/backup.lock /usr/local/bin/backup.sh`.

## Backups with rotation

```bash
#!/usr/bin/env bash
# file: backup.sh
set -euo pipefail
src="${1:?usage: backup.sh SOURCE_DIR DEST_DIR [KEEP]}"
dest="${2:?usage: backup.sh SOURCE_DIR DEST_DIR [KEEP]}"
keep="${3:-7}"

mkdir -p -- "$dest"
stamp=$(date +%Y%m%d-%H%M%S)
archive="$dest/$(basename "$src")-$stamp.tar.gz"

tar -czf "$archive.part" -C "$(dirname "$src")" "$(basename "$src")"
tar -tzf "$archive.part" > /dev/null     # verify the archive can be read
mv -- "$archive.part" "$archive"
echo "created $(basename "$archive")"

# keep only the newest $keep archives (names sort by date)
mapfile -t old < <(ls -1 "$dest"/*.tar.gz | sort | head -n -"$keep")
for f in "${old[@]}"; do
  rm -- "$f" && echo "removed old $(basename "$f")"
done
```

Simulating four runs with `keep=2` (with fake dates, since real runs would be a second apart):

```text
created data-20261212-020000.tar.gz
removed old data-20261209-020000.tar.gz
removed old data-20261210-020000.tar.gz
--- left in backups/:
data-20261211-020000.tar.gz
data-20261212-020000.tar.gz
```

(The new archive's name is normalised to 2026-12-12 02:00 here.) Notes:

- Writing to `.part` and renaming means a half-written archive never looks like a valid backup.
- Here `ls | sort` is acceptable because the script itself controls the names (no spaces). With arbitrary names, use `find -print0`.
- `tar -czf … -C parent dir` stores relative paths, so restoring doesn't overwrite absolute locations.
- Copy backups **off the machine** (another server, object storage), and **test restores** (Cloud course, lesson 3.3). For syncing folders, `rsync -a --delete src/ dest/` copies only changes; check `--delete` with `--dry-run` first.

## Permissions

Scripts that create sensitive files should set restrictive permissions: `umask 077` at the top makes new files readable only by their owner. Don't run scripts as root unless they need it; use a dedicated user for scheduled jobs.

## Common mistakes

- **Fixed temp file names** in `/tmp`.
- **Writing directly over important files.**
- **`touch`-based lock files** left behind after crashes.
- **Backups never rotated**, or never tested, or kept on the same disk.

## Try it

1. Why must the temporary file for an atomic replacement be in the same folder as the target?
2. Change `backup.sh` so it refuses to run if the destination has less than 1 GB free (hint: `df --output=avail -B1G "$dest" | tail -n 1`).

Possible answers: 1. `mv` is atomic only within one file system; across file systems it becomes a copy followed by a delete, and readers could see a partial file. 2. After `mkdir -p`, add `free=$(df --output=avail -B1G -- "$dest" | tail -n 1 | tr -d ' ')` and `(( free >= 1 )) || { echo "error: less than 1 GB free in $dest" >&2; exit 1; }`.

## Summary

- Use `mktemp` and an `EXIT` trap for temporary files.
- Replace files atomically: write a temp file in the same folder, validate, `mv`.
- `flock` prevents overlapping runs and releases automatically.
- Timestamped, verified backups with rotation; copy them elsewhere and test restores; set restrictive permissions.

## Key terms

- **Temporary file:** A short-lived file with a unique, unpredictable name.
- **Atomic operation:** An operation that happens completely or not at all.
- **File lock:** A mechanism that lets only one process hold a resource.
- **Backup rotation:** Keeping a fixed number of recent backups and deleting older ones.
- **umask:** The default permission mask for new files.
