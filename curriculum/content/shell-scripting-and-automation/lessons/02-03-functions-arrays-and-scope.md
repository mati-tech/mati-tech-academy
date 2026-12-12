---
title: "Functions, arrays and scope"
module: 2
position: 3
minutes: 30
objectives:
  - Write functions with arguments and local variables
  - Return results through output and exit codes
  - Use indexed arrays safely
  - Use associative arrays for lookups and counting
skills: [bash-scripting]
sources:
  - title: "GNU Bash Manual: Shell functions"
    url: https://www.gnu.org/software/bash/manual/html_node/Shell-Functions.html
  - title: "GNU Bash Manual: Arrays"
    url: https://www.gnu.org/software/bash/manual/html_node/Arrays.html
---

## Why this matters

Without functions, scripts become long lists of repeated commands. Functions give names to steps ("backup_database", "log"), keep variables from leaking, and make scripts readable and testable. Arrays let you keep lists of servers, files or options without fragile space-separated strings.

## Functions

```bash
#!/usr/bin/env bash
# file: functions.sh

log() {                                   # a helper used everywhere
  printf '%s [%s] %s\n' "$(date +%H:%M:%S)" "$1" "$2" >&2
}

is_port_open() {                          # returns success or failure, like a command
  local host="$1" port="$2"
  timeout 1 bash -c "</dev/tcp/$host/$port" 2>/dev/null
}

file_size_kb() {                          # returns a value by printing it
  local file="$1"
  echo $(( $(wc -c < "$file") / 1024 ))
}

log INFO "starting checks"
if is_port_open 127.0.0.1 1; then log INFO "port 1 open"; else log WARN "port 1 closed"; fi
head -c 5000 /dev/zero > data.bin
size=$(file_size_kb data.bin)
log INFO "data.bin is ${size} KB"
```

```text
12:00:00 [INFO] starting checks
12:00:00 [WARN] port 1 closed
12:00:00 [INFO] data.bin is 4 KB
```

(Times replaced with 12:00:00 here.) Key points:

- Define with `name() { … }` before calling it. Call it like a command: `log INFO "message"`; inside, its arguments are `$1`, `$2`, `"$@"`.
- **`local`** keeps variables inside the function. Without it, every variable is **global** and functions overwrite each other's values.
- Functions "return" data by **printing** it (captured with `$( )`), and success or failure with their **exit code** (`return 0` / `return 1`, or the last command's code). `return` can't return strings.
- `is_port_open` uses Bash's `/dev/tcp/host/port` feature, with `timeout` so it can't hang.

## Indexed arrays

```bash
#!/usr/bin/env bash
# file: arrays.sh
servers=("web1" "web 2" "db1")            # note the element with a space
servers+=("cache1")                       # append

echo "count: ${#servers[@]}"
echo "first: ${servers[0]}"
for s in "${servers[@]}"; do              # quoted [@]: each element kept whole
  echo "  - $s"
done

opts=(--archive --verbose)                # arrays are perfect for command options
[[ -n "${DRY_RUN:-}" ]] && opts+=(--dry-run)
printf 'would run: cp %s\n' "${opts[*]}"
```

```text
count: 4
first: web1
  - web1
  - web 2
  - db1
  - cache1
would run: cp --archive --verbose --dry-run
```

- Always use **`"${array[@]}"`** with quotes to expand elements correctly.
- `${#array[@]}` is the length; `${array[i]}` one element; `array+=(x)` appends.
- Building command options in an array avoids the quoting mess of building them in a string.

## Associative arrays

Associative arrays map keys to values (like a Python dictionary). Declare them with `declare -A`:

```bash
#!/usr/bin/env bash
# file: count-status.sh
# Count HTTP status codes in a simple access log (status is field 9).
declare -A counts=()
while read -r _ _ _ _ _ _ _ _ status _; do
  counts[$status]=$(( ${counts[$status]:-0} + 1 ))
done < access.log

for code in $(printf '%s\n' "${!counts[@]}" | sort); do
  echo "$code: ${counts[$code]}"
done
```

```text
200: 3
404: 1
500: 1
```

`${!counts[@]}` lists the keys; `${counts[$status]:-0}` uses 0 for a key not seen yet. (Lesson 3.3 does the same job with a one-line pipeline; choose whichever is clearer.)

## Common mistakes

- **Forgetting `local`**, so a function silently changes the caller's variables.
- **Trying to `return "text"`**: print it instead.
- **`${array[@]}` without quotes**, splitting elements with spaces.
- **Using an associative array without `declare -A`**: Bash treats it as an indexed array and the keys become 0.

## Try it

1. Write a function `require_command NAME` that exits the script with an error message if a command isn't installed (hint: `command -v`).
2. Store three folder paths (one with a space) in an array and print the disk usage of each with `du -sh`.

Possible answers: 1. `require_command() { command -v "$1" > /dev/null || { echo "error: $1 is required" >&2; exit 1; }; }`, then `require_command jq`. 2. `dirs=("/etc" "/var/log" "$HOME/My Documents")`; `for d in "${dirs[@]}"; do du -sh -- "$d"; done` (or simply `du -sh -- "${dirs[@]}"`).

## Summary

- Functions group steps; use `local` for their variables; print results and return exit codes.
- Indexed arrays hold lists; always expand them as `"${arr[@]}"`; they're ideal for command options.
- Associative arrays (`declare -A`) map keys to values for lookups and counting.

## Key terms

- **Function:** A named group of commands that can take arguments.
- **local:** A keyword making a variable private to a function.
- **Indexed array:** A list of values accessed by number.
- **Associative array:** A map from string keys to values.
- **Global variable:** A variable visible throughout the script.
