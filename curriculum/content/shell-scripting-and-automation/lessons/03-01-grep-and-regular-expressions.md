---
title: grep and regular expressions
module: 3
position: 1
minutes: 30
objectives:
  - Search files and output with grep and its key options
  - Write basic and extended regular expressions
  - Extract matching parts with grep -o
  - Search folders recursively and safely
skills: [text-processing]
sources:
  - title: "GNU grep manual"
    url: https://www.gnu.org/software/grep/manual/grep.html
  - title: "GNU grep manual: Regular expressions"
    url: https://www.gnu.org/software/grep/manual/html_node/Regular-Expressions.html
---

## Why this matters

Logs, configuration files, CSV exports and command output are all text. Finding the lines that matter, such as every failed login, every error in the last hour or every IP address, is the first step of most troubleshooting and reporting. `grep` with regular expressions does it in one command.

## grep basics

We'll use a small sample log, saved as `app.log`:

```text
2026-12-12 09:58:12 INFO  user=ali action=login ip=10.0.0.5
2026-12-12 09:59:40 WARN  user=sara action=login ip=10.0.0.9 attempts=3
2026-12-12 10:01:02 ERROR user=ali action=payment ip=10.0.0.5 code=E402
2026-12-12 10:03:15 INFO  user=mati action=logout ip=192.168.1.20
2026-12-12 10:05:51 error user=bot action=scan ip=203.0.113.7
```

```bash
grep ERROR app.log              # lines containing ERROR
grep -i error app.log           # ignore case
grep -c -i error app.log        # count matching lines
grep -v INFO app.log            # lines NOT matching
grep -n user=ali app.log        # with line numbers
```

```text
--- -i error
2026-12-12 10:01:02 ERROR user=ali action=payment ip=10.0.0.5 code=E402
2026-12-12 10:05:51 error user=bot action=scan ip=203.0.113.7
--- -c -i error
2
--- -n user=ali
1:2026-12-12 09:58:12 INFO  user=ali action=login ip=10.0.0.5
3:2026-12-12 10:01:02 ERROR user=ali action=payment ip=10.0.0.5 code=E402
```

Other useful options: `-w` (whole words), `-l` (only file names), `-r` (recursive), `-A 2` / `-B 2` / `-C 2` (lines after, before, around a match), `-q` (quiet, for `if`), `-F` (fixed string, no regex), `-e` for several patterns.

## Regular expressions

A **regular expression** (regex) describes a text pattern:

| Pattern | Matches |
| --- | --- |
| `.` | any one character |
| `^` / `$` | start / end of line |
| `[abc]`, `[0-9]`, `[^0-9]` | one character from a set / not in it |
| `*` | the previous item 0 or more times |
| `+` / `?` | 1 or more / 0 or 1 time (extended) |
| `{3}`, `{2,4}` | exact count / range (extended) |
| `(a\|b)` | group, alternatives (extended) |
| `\b` | word boundary (GNU) |

grep uses **basic** regexes by default, where `+ ? { } ( ) |` need backslashes. Use **`grep -E`** (extended) to write them normally. Quote patterns in **single quotes** so the shell doesn't touch them.

```bash
grep -E '^2026-12-12 10:0[0-4]' app.log                  # between 10:00 and 10:04
grep -E 'action=(login|logout)' app.log                  # either action
grep -E 'code=E[0-9]{3}$' app.log                        # error codes at line end
```

```text
--- 10:00-10:04
2026-12-12 10:01:02 ERROR user=ali action=payment ip=10.0.0.5 code=E402
2026-12-12 10:03:15 INFO  user=mati action=logout ip=192.168.1.20
--- login|logout
2026-12-12 09:58:12 INFO  user=ali action=login ip=10.0.0.5
2026-12-12 09:59:40 WARN  user=sara action=login ip=10.0.0.9 attempts=3
2026-12-12 10:03:15 INFO  user=mati action=logout ip=192.168.1.20
--- codes
2026-12-12 10:01:02 ERROR user=ali action=payment ip=10.0.0.5 code=E402
```

## Extracting with -o

`-o` prints only the matching part, one per line, which is great for pulling values out:

```bash
grep -oE 'ip=[0-9.]+' app.log | cut -d= -f2 | sort -u
```

```text
10.0.0.5
10.0.0.9
192.168.1.20
203.0.113.7
```

(`cut` and `sort` come in lesson 3.3.) The pattern `[0-9.]+` is loose: it would also match `999.1`. Strict IP or email validation needs longer patterns; for logs, a loose pattern is usually fine.

## Searching folders

```bash
grep -rn --include='*.conf' 'listen' /etc/nginx/     # recursive, only .conf files
grep -rl 'TODO' src/                                   # which files mention TODO
```

`ripgrep` (`rg`) is a faster alternative that respects `.gitignore`, if it's installed.

## Common mistakes

- **Unquoted patterns** (`grep -E ^a.*$ file`): the shell may expand `*`.
- **Forgetting `-E`** for `+`, `?`, `{}` and `|`.
- **`.` meaning "any character"**: `grep 1.2` also matches `1x2`; use `1\.2` or `-F`.
- **`grep -c` counts lines**, not matches (use `-o … | wc -l` for matches).

## Try it

1. Show all lines from users `ali` or `sara` that are not INFO.
2. Extract all the `user=` values and show each user once.

Possible answers: 1. `grep -E 'user=(ali|sara) ' app.log | grep -v INFO` (shows sara's WARN and ali's ERROR). 2. `grep -oE 'user=[a-z]+' app.log | cut -d= -f2 | sort -u` (ali, bot, mati, sara).

## Summary

- `grep` finds matching lines; `-i`, `-v`, `-c`, `-n`, `-w`, `-r`, `-l`, `-C` and `-q` cover most needs.
- Regexes describe patterns; use `grep -E` and single quotes.
- `grep -o` extracts matches for further processing.
- Escape dots or use `-F` for literal text.

## Key terms

- **Regular expression:** A pattern describing a set of strings.
- **Anchor:** `^` or `$`, matching the start or end of a line.
- **Character class:** A set of characters in brackets, such as `[0-9]`.
- **Quantifier:** How many times an item repeats (`*`, `+`, `?`, `{n}`).
- **Extended regex:** The syntax enabled by `grep -E`.
