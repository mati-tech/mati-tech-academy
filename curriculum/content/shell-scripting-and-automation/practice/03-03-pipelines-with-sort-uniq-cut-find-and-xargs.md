---
title: Log analysis report
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

Use a web server access log in the common "combined" format: your own, a sample from the internet that you're allowed to use, or generate one with a short script (at least 500 lines with varied IPs, paths, status codes and times).

Write `log-report.sh LOGFILE` that prints a report with these sections, each produced by a pipeline:

1. Total requests and number of unique client IPs.
2. Top 10 IPs by number of requests.
3. Requests per status code, sorted by code.
4. Top 10 requested paths that returned 404.
5. Requests per hour of the day (00–23), as a simple text bar chart (for example one `#` per 10 requests, built with awk).
6. Total bytes sent, in megabytes with two decimals.
7. The 5 IPs with the most 4xx/5xx responses, with their counts.

Then:

8. Run ShellCheck on the script and fix every warning.
9. Explain in a paragraph which section was hardest and how you built the pipeline step by step.

## What to hand in

Your script, the report it produced, the ShellCheck output (clean), and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct counts for sections 1–3 | 5 |
| Correct 404 paths and errors-per-IP sections | 5 |
| Hourly bar chart and byte total | 5 |
| ShellCheck-clean, readable script | 3 |
| Explanation of the pipeline-building process | 2 |
