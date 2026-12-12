---
title: "Pipelines with sort, uniq, cut, find and xargs"
module: 3
position: 3
minutes: 30
objectives:
  - Combine small tools into readable pipelines
  - Count and rank values with sort and uniq
  - Find files by name, age and size with find
  - Act on many files safely with find -exec and xargs
skills: [text-processing]
sources:
  - title: "GNU Coreutils manual"
    url: https://www.gnu.org/software/coreutils/manual/coreutils.html
  - title: "GNU Findutils manual"
    url: https://www.gnu.org/software/findutils/manual/html_mono/find.html
---

## Why this matters

The Unix idea is small tools that each do one thing well, connected by pipes. A five-step pipeline can answer "which IP addresses caused the most errors today?" in one line, without writing a program. And `find` with `xargs` or `-exec` lets you act on thousands of files at once, which is powerful and therefore worth doing carefully.

## The toolbox

| Tool | Does | Example |
| --- | --- | --- |
| `sort` | Sorts lines | `sort -n` numbers, `-r` reverse, `-k2` by field 2, `-t,` separator, `-u` unique |
| `uniq` | Collapses adjacent duplicates (sort first!) | `uniq -c` counts |
| `cut` | Selects fields or characters | `cut -d, -f2,4` |
| `wc` | Counts lines, words, bytes | `wc -l` |
| `head` / `tail` | First / last lines | `head -n 5`, `tail -f` follows a growing log |
| `tr` | Translates or deletes characters | `tr 'a-z' 'A-Z'`, `tr -d '\r'` |
| `tee` | Writes to a file and passes the data on | `… \| tee report.txt` |

## A classic: top values

Using the access log from lesson 2.3 (status code in field 9, IP in field 1):

```bash
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -n 3     # top IPs
awk '$9 >= 400 {print $9}' access.log | sort | uniq -c                   # error codes
```

```text
--- top IPs
      3 10.0.0.1
      2 10.0.0.2
      1 10.0.0.3
--- error codes
      2 404
      1 500
```

Read pipelines left to right: extract the field, sort so duplicates are adjacent, count, sort by count descending, keep the top. Build them step by step, checking the output after each `|`.

## find

`find` walks a folder tree and selects files by tests:

```bash
find /var/log -name '*.log' -type f              # by name (quote the pattern)
find . -type f -mtime +30                         # modified more than 30 days ago
find . -type f -size +100M                        # bigger than 100 MB
find . -type d -empty                             # empty directories
find . -name '*.tmp' -mmin -60                    # changed in the last hour
```

Tests combine with AND by default; use `-o` for OR and `!` for NOT.

## Acting on files

```bash
find . -name '*.log' -mtime +7 -exec gzip {} +          # compress old logs
find . -name '*.tmp' -type f -print0 | xargs -0 rm --   # delete temp files
find . -name '*.txt' -print0 | xargs -0 grep -l 'TODO'  # which files contain TODO
```

- `-exec cmd {} +` runs the command with many files at once; `{} \;` runs it once per file.
- `xargs` turns input lines into arguments. Always pair **`find -print0` with `xargs -0`** so names with spaces or newlines are safe. `--` stops a name like `-rf` being read as an option.
- `find … -delete` deletes directly.

**Before deleting anything, run the same `find` without the action** and read the list. A wrong path or a missing `-name` deletes everything below it.

```bash
mkdir -p cleanup && cd cleanup && touch "old report.tmp" keep.txt a.tmp
find . -name '*.tmp' -type f                 # 1. look first
find . -name '*.tmp' -type f -print0 | xargs -0 rm --   # 2. then act
ls
```

```text
--- would delete:
./a.tmp
./old report.tmp
--- left:
keep.txt
```

## Common mistakes

- **`uniq` without `sort`**: it only merges adjacent duplicates.
- **`sort` on numbers without `-n`**: "10" sorts before "9".
- **`find | xargs rm` without `-print0`/`-0`**, breaking on spaces.
- **Deleting without a dry run.**
- **Unquoted `-name *.log`**: the shell expands it before `find` sees it.

## Try it

1. From `orders.csv` (lesson 3.2), list customers by number of orders, most first.
2. Find all files larger than 50 MB in your home folder and show them sorted by size.

Possible answers: 1. `tail -n +2 orders.csv | cut -d, -f2 | sort | uniq -c | sort -rn` (ali 2, then mati and sara 1). 2. `find ~ -type f -size +50M -print0 | xargs -0 du -h | sort -h` (or `find ~ -type f -size +50M -exec du -h {} + | sort -h`).

## Summary

- Pipelines chain small tools; build and check them step by step.
- `sort | uniq -c | sort -rn | head` ranks values.
- `find` selects files by name, type, age and size.
- Act with `-exec … {} +` or `-print0 | xargs -0`; always look before deleting.

## Key terms

- **Pipeline:** Commands connected by pipes.
- **Filter:** A tool that reads input, transforms it and writes output.
- **find test:** A condition such as `-name`, `-mtime` or `-size`.
- **xargs:** A tool that builds command arguments from input.
- **Dry run:** Running a command without its destructive action to check what it would do.
