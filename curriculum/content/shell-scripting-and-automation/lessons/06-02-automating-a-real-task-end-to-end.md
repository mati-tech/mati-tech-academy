---
title: Automating a real task end to end
module: 6
position: 2
minutes: 35
objectives:
  - Turn a manual routine into requirements for a script
  - Build a complete, robust automation step by step
  - Schedule, log and alert on it
  - Document and maintain it
skills: [bash-scripting, text-processing, robust-automation]
sources:
  - title: "Greg's Wiki: BashGuide – Practices"
    url: https://mywiki.wooledge.org/BashGuide/Practices
  - title: "Google Shell Style Guide"
    url: https://google.github.io/styleguide/shellguide.html
---

## Why this matters

Individual techniques are only useful when combined into something that runs for months without attention. This lesson builds a complete automation of a typical admin routine, the morning server check, using everything from the course, and shows how to put it into service.

## The manual routine and its requirements

Every morning an admin logs in and checks: disk space, the number of errors in application logs since yesterday, and whether the web app answers. Requirements for the script:

1. Check disk usage of chosen mount points; warn above a threshold (default 80%).
2. Count `ERROR` lines in `*.log` files in a log folder modified in the last day.
3. Check that a URL answers with HTTP 200 within 5 seconds.
4. Write a report to stdout (and optionally a file), log to stderr.
5. Exit 0 if everything is fine, 1 if any check fails, 2 for usage errors.
6. Optional: send the report to a chat webhook when something fails.
7. Safe to run from a timer: strict mode, no prompts, locking, absolute paths.

## The script

```bash
#!/usr/bin/env bash
# file: morning-check.sh
# Daily health check: disk usage, log errors and a URL. Exit 1 if any check fails.
set -euo pipefail
PATH=/usr/local/bin:/usr/bin:/bin

usage() { echo "usage: $(basename "$0") [-t PERCENT] [-l LOG_DIR] [-u URL] [-w WEBHOOK_URL] MOUNT..." >&2; }
log()   { printf '%s %s\n' "$(date '+%F %T')" "$*" >&2; }

threshold=80 log_dir="" url="" webhook=""
while getopts ":t:l:u:w:h" opt; do
  case "$opt" in
    t) threshold="$OPTARG" ;;  l) log_dir="$OPTARG" ;;
    u) url="$OPTARG" ;;        w) webhook="$OPTARG" ;;
    h) usage; exit 0 ;;        *) usage; exit 2 ;;
  esac
done
shift $(( OPTIND - 1 ))
(( $# >= 1 )) || { usage; exit 2; }
[[ "$threshold" =~ ^[0-9]+$ ]] || { echo "error: -t needs a number" >&2; exit 2; }

exec 9> "${TMPDIR:-/tmp}/morning-check.lock"
flock -n 9 || { log "already running"; exit 0; }

report=() failed=0
ok()   { report+=("OK    $*"); }
fail() { report+=("FAIL  $*"); failed=1; }

# 1. disk usage
for mount in "$@"; do
  if pct=$(df --output=pcent -- "$mount" 2>/dev/null | tail -n 1 | tr -dc '0-9'); then
    if (( pct >= threshold )); then fail "disk $mount at ${pct}% (limit ${threshold}%)"
    else ok "disk $mount at ${pct}%"; fi
  else
    fail "disk $mount: cannot read usage"
  fi
done

# 2. errors in recent logs
if [[ -n "$log_dir" ]]; then
  errors=$(find "$log_dir" -name '*.log' -type f -mtime -1 -print0 \
           | xargs -0 --no-run-if-empty grep -h -c 'ERROR' \
           | awk '{s += $1} END {print s + 0}')
  if (( errors > 0 )); then fail "$errors ERROR line(s) in $log_dir in the last day"
  else ok "no errors in $log_dir"; fi
fi

# 3. URL check
if [[ -n "$url" ]]; then
  code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 -- "$url" || true)
  if [[ "$code" == "200" ]]; then ok "$url answered 200"
  else fail "$url answered ${code:-nothing}"; fi
fi

# report and alert
printf '%s\n' "Morning check on $(hostname) at $(date '+%F %H:%M')" "${report[@]}"
if (( failed )) && [[ -n "$webhook" ]]; then
  text=$(printf '%s\n' "${report[@]}")
  jq -n --arg text "$text" '{text: $text}' \
    | curl -fsS --max-time 10 -H 'Content-Type: application/json' -d @- -- "$webhook" > /dev/null \
    || log "warning: could not send alert"
fi
log "finished, failed=$failed"
exit "$failed"
```

A test run with a log folder containing errors, a low threshold, and a URL nobody listens on (so the checks fail on purpose):

```text
Morning check on web1 at 2026-12-12 07:00
FAIL  disk / at 37% (limit 1%)
FAIL  2 ERROR line(s) in applogs in the last day
FAIL  http://127.0.0.1:9 answered 000
2026-12-12 07:00:00 finished, failed=1
exit code: 1
```

(Host name, times and the disk percentage are normalised for the example.) Every requirement maps to a few lines you've met in this course: options and validation (4.2), locking (5.2), strict mode and exit codes (4.1), safe `find`/`xargs` (3.3), `awk` totals (3.2), `curl` with timeouts and `jq`-built JSON (5.3).

## Putting it into service

1. **Install** it: `sudo install -m 755 morning-check.sh /usr/local/bin/morning-check`.
2. **Configure** secrets outside the script: an `EnvironmentFile=/etc/morning-check.env` (mode 600) holding `WEBHOOK_URL=…`.
3. **Schedule** it with a systemd service and timer (lesson 5.1):

```ini
# /etc/systemd/system/morning-check.service
[Service]
Type=oneshot
EnvironmentFile=/etc/morning-check.env
ExecStart=/usr/local/bin/morning-check -l /var/log/myapp -u https://shop.example.com/health -w ${WEBHOOK_URL} / /var
```

```ini
# /etc/systemd/system/morning-check.timer
[Timer]
OnCalendar=*-*-* 07:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

4. **Verify**: `sudo systemctl start morning-check.service`, then `journalctl -u morning-check.service`; break something on purpose (a low threshold) and confirm the alert arrives.
5. **Document**: a README with what it checks, options, where logs go, who gets alerts, and how to change thresholds. Keep it in Git with ShellCheck and tests in CI (lesson 4.3).

## Maintaining it

- Review alerts: too many false alarms and people stop reading them; adjust thresholds.
- Add checks when incidents reveal gaps (for example certificate expiry dates).
- When it grows past a couple of hundred lines, consider rewriting it in Python (lesson 6.1) or using a monitoring system (Prometheus, Zabbix, a cloud monitoring service).

## Common mistakes

- **Starting with code** instead of writing down requirements.
- **Secrets in the script or the unit file** checked into Git.
- **Never testing the failure path**, so the alert itself is broken.
- **No owner**: nobody knows who maintains the script or reads its alerts.

## Try it

Add a fourth check: warn if a TLS certificate expires within 14 days. (Hint: `openssl s_client -connect host:443 -servername host </dev/null 2>/dev/null | openssl x509 -noout -enddate`, then `date -d` to convert the date to seconds.)

Possible answer: get `end=$(… | cut -d= -f2)`, compute `days=$(( ( $(date -d "$end" +%s) - $(date +%s) ) / 86400 ))`, then `if (( days < 14 )); then fail "certificate for $host expires in $days days"; else ok "certificate valid for $days days"; fi`. Add a `-c HOST` option, and handle the case where the connection fails (empty `end`) as a failure.

## Summary

- Start from the manual routine and write requirements, including exit codes and failure behaviour.
- Combine options, validation, strict mode, locking, safe file handling, text processing, curl and jq.
- Install, configure secrets separately, schedule with a timer, verify the failure path and document.
- Maintain: tune alerts, add checks, and move to Python or a monitoring system when it outgrows Bash.

## Key terms

- **Requirements:** A written description of what the automation must do.
- **Health check:** A test that a system or service works.
- **EnvironmentFile:** A systemd setting that loads variables from a file.
- **False alarm:** An alert for a situation that doesn't need action.
