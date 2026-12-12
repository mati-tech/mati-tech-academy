---
title: Calling APIs and processing JSON
module: 5
position: 3
minutes: 30
objectives:
  - Call web APIs from scripts with curl, safely and reliably
  - Select, filter and transform JSON with jq
  - Build JSON for requests without breaking quoting
  - Keep API tokens out of scripts and logs
skills: [text-processing, robust-automation]
sources:
  - title: "curl manual"
    url: https://curl.se/docs/manpage.html
  - title: "jq manual"
    url: https://jqlang.org/manual/
---

## Why this matters

Modern automation talks to services: create a ticket, post an alert to a chat channel, query a cloud API, check a deployment's status. Those services speak JSON over HTTP. With `curl` and `jq`, a shell script can do it in a few lines, if you handle errors, timeouts and secrets properly.

## curl for scripts

```bash
curl --fail --silent --show-error --max-time 10 \
     -H "Accept: application/json" \
     "https://api.example.com/status"
```

- **`--fail`** (`-f`): exit with an error on HTTP 4xx/5xx instead of printing the error page as if it were data.
- **`--silent --show-error`** (`-sS`): no progress bar, but still show errors.
- **`--max-time`**: never hang forever; `--retry 3` retries temporary failures.
- `-o file` saves to a file; `-w '%{http_code}'` prints the status code.

## jq basics

We'll use a sample response saved as `servers.json`:

```json
{"servers": [
  {"name": "web1", "region": "eu", "cpu": 42, "status": "running", "tags": ["web", "prod"]},
  {"name": "web2", "region": "eu", "cpu": 91, "status": "running", "tags": ["web", "prod"]},
  {"name": "db1",  "region": "us", "cpu": 63, "status": "stopped", "tags": ["db"]}
]}
```

```bash
jq '.servers[0].name' servers.json                       # one value (as JSON)
jq -r '.servers[].name' servers.json                     # all names, raw text
jq -r '.servers[] | select(.cpu > 60) | "\(.name) \(.cpu)%"' servers.json
jq '[.servers[] | select(.status == "running")] | length' servers.json
jq -r '.servers[] | [.name, .region, .cpu] | @csv' servers.json
jq '{total: (.servers | length), regions: ([.servers[].region] | unique)}' servers.json
```

```text
--- first name
"web1"
--- names
web1
web2
db1
--- busy
web2 91%
db1 63%
--- running count
2
--- csv
"web1","eu",42
"web2","eu",91
"db1","us",63
--- summary
{"total":3,"regions":["eu","us"]}
```

(The last command used `-c` for compact output.) The pieces: `.field` selects, `[]` iterates over an array, `|` pipes inside jq, `select(condition)` filters, `"\(.x)"` builds strings, `-r` prints raw strings without quotes, `@csv` formats CSV, and `[ … ]` and `{ … }` build new arrays and objects.

## Using results in a script

```bash
busy=$(jq -r '.servers[] | select(.cpu > 80) | .name' servers.json)
if [[ -n "$busy" ]]; then
  echo "high CPU on: $busy"
fi

while IFS=$'\t' read -r name cpu; do
  echo "$name uses $cpu% CPU"
done < <(jq -r '.servers[] | [.name, .cpu] | @tsv' servers.json)
```

`@tsv` produces tab-separated fields that `read` splits safely.

## Sending JSON

Never build JSON by pasting variables into a string: a quote or newline in the value breaks it (or injects fields). Let jq build it:

```bash
message='Disk on "web2" is 91% full'
payload=$(jq -n --arg text "$message" --arg host "web2" '{text: $text, host: $host}')
echo "$payload"
```

```text
{"text":"Disk on \"web2\" is 91% full","host":"web2"}
```

Then send it, for example to a chat webhook:

```bash
curl -fsS --max-time 10 -X POST -H "Content-Type: application/json" \
     -d "$payload" "$CHAT_WEBHOOK_URL"
```

`--arg` passes strings; `--argjson` passes numbers, booleans or JSON.

## Secrets

- Read tokens from the **environment** or a protected file (`chmod 600`), never hard-code them: `: "${API_TOKEN:?set API_TOKEN}"`.
- Pass them in headers: `-H "Authorization: Bearer $API_TOKEN"`. On shared machines, command-line arguments can be visible to other users in the process list; curl can read headers from a file (`-H @headers.txt`) to avoid that.
- Don't `set -x` around them or log full requests.
- Webhook URLs often contain secrets too: treat them like passwords.

## Common mistakes

- **No `--fail`**, so an HTML error page is processed as data.
- **No timeout.**
- **Building JSON with string concatenation.**
- **Parsing JSON with grep and sed** instead of jq.
- **Tokens in scripts committed to Git.**

## Try it

1. Print the names of servers in region `eu` that are running, separated by commas (hint: `join(",")`).
2. Build the JSON `{"name": "web3", "cpu": 15, "tags": ["web"]}` with `jq -n`, passing the name with `--arg` and the CPU with `--argjson`.

Possible answers: 1. `jq -r '[.servers[] | select(.region == "eu" and .status == "running") | .name] | join(",")' servers.json` prints `web1,web2`. 2. `jq -n --arg name web3 --argjson cpu 15 '{name: $name, cpu: $cpu, tags: ["web"]}'`.

## Summary

- Script curl calls with `-fsS`, `--max-time` and retries.
- jq selects (`.a.b`, `[]`), filters (`select`), transforms (`{}`, `[]`, string templates) and formats (`-r`, `@csv`, `@tsv`).
- Build request JSON with `jq -n --arg`, never by string concatenation.
- Keep tokens in the environment or protected files, out of logs and Git.

## Key terms

- **JSON:** A text format for structured data.
- **jq:** A command-line JSON processor.
- **Filter (jq):** An expression that transforms JSON input to output.
- **Webhook URL:** An address that accepts messages, often containing a secret.
