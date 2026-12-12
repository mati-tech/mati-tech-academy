---
title: A streaming log analyser CLI
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Write a Node.js command-line tool with no runtime dependencies:

1. `node loganalyse.js access.log --top 5` streams a web server access log (generate a large sample file of at least 1 million lines with a script).
2. Report: total requests, status code counts, top N paths, top N IP addresses, requests per hour.
3. Support `--json` output and `--since 2026-01-01T00:00:00Z` filtering; validate arguments with `util.parseArgs` and exit with code 1 on bad input.
4. Show that memory stays low (print `process.memoryUsage().heapUsed` at the end) compared with a `readFile` version.
5. Optionally add a tiny HTTP server mode serving the report as JSON.

## What to hand in

A link to your code and a text answer with sample output and the memory comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Streaming implementation that handles large files | 6 |
| Correct statistics | 5 |
| Argument parsing, exit codes, JSON output | 5 |
| Memory comparison explained | 4 |
