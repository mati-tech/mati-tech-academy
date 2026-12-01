---
title: Write a log report script
kind: lab
submit: text
points: 15
minutes: 45
---

## Task

Web servers write one line per request to an access log. You'll write a script that summarises one.

First create a small sample log by running this block in your terminal:

```bash
cat > ~/access.log <<'LOG'
198.51.100.7 - - [01/Dec/2026:09:00:01] "GET / HTTP/1.1" 200
203.0.113.4 - - [01/Dec/2026:09:00:05] "GET /about HTTP/1.1" 200
198.51.100.7 - - [01/Dec/2026:09:01:12] "GET /missing HTTP/1.1" 404
192.0.2.33 - - [01/Dec/2026:09:02:40] "GET / HTTP/1.1" 200
198.51.100.7 - - [01/Dec/2026:09:03:02] "GET /contact HTTP/1.1" 200
203.0.113.4 - - [01/Dec/2026:09:04:17] "GET /old-page HTTP/1.1" 404
192.0.2.33 - - [01/Dec/2026:09:05:55] "POST /contact HTTP/1.1" 200
198.51.100.7 - - [01/Dec/2026:09:06:30] "GET / HTTP/1.1" 200
LOG
```

Then write `~/bin/log-report.sh` so that `log-report.sh FILE`:

1. Exits with status 1 and a message on stderr if no file is given, or if the file doesn't exist.
2. Prints the total number of requests (lines).
3. Prints the number of requests that ended in `404`.
4. Prints the top 3 IP addresses (the first field) with their request counts, busiest first. Hint: `cut`, `sort`, `uniq -c`, `sort -rn`, `head` (lesson 5.1).
5. Uses at least one variable, one `if` and the `"$1"` argument, and starts with `#!/usr/bin/env bash` and `set -euo pipefail`.

For the sample log, your report should contain these numbers (the layout is up to you):

```text
Requests: 8
Not found (404): 2
Top IPs:
      4 198.51.100.7
      2 203.0.113.4
      2 192.0.2.33
```

(`203.0.113.4` and `192.0.2.33` both have 2 requests, so they may appear in either order.)

Then run it with no argument and with a file that doesn't exist, and show `echo $?` after each.

## What to hand in

Your script, its output on the sample log, and the two error runs with their exit status.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct total and 404 count | 4 |
| Correct top 3 IPs with counts | 4 |
| Missing or wrong argument handled with stderr message and exit 1 | 4 |
| Readable script: shebang, set options, variables, quoting, comments | 3 |
