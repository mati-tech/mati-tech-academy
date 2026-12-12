---
title: An API report with curl and jq
kind: homework
submit: text
points: 15
minutes: 90
---

## Task

Use a public JSON API that needs no key or a free key (for example the GitHub REST API for a public organisation's repositories, or an open-data API of your country or city).

1. Write `api-report.sh` that fetches the data with `curl -fsS --max-time 10` (with `--retry 2`), and exits with a clear error if the request fails.
2. Using jq only (no grep or sed on the JSON), produce:
   - the number of items;
   - a table of the top 5 items by some numeric field (for GitHub: stars), formatted with `@tsv` and `column -t`;
   - a count of items per category (for GitHub: language), sorted by count;
   - a CSV file with three fields of your choice for all items.
3. If the API is paginated, fetch at least two pages and combine them (`jq -s 'add'` or `jq -s '[.[][]]'`).
4. Build a JSON summary with `jq -n --arg/--argjson` and print it (as if sending it to a chat webhook).
5. Read any key or token from an environment variable and make sure it never appears in output or logs.

## What to hand in

Your script, its output, the first lines of the CSV file, and a note on which API you used and its rate limits.

## How it's graded

| Criterion | Points |
| --- | --- |
| Robust curl usage with errors and timeouts | 3 |
| Correct jq count, top 5 table and per-category counts | 5 |
| CSV export | 2 |
| Pagination handled | 2 |
| Summary JSON built safely; secret handling | 3 |
