---
title: When to use Python instead
module: 6
position: 1
minutes: 30
objectives:
  - Recognise when a task has outgrown a shell script
  - Run commands safely from Python with subprocess
  - Work with files and paths using pathlib
  - Parse CSV and JSON properly in Python
skills: [robust-automation]
sources:
  - title: "Python documentation: subprocess"
    url: https://docs.python.org/3/library/subprocess.html
  - title: "Python documentation: pathlib"
    url: https://docs.python.org/3/library/pathlib.html
  - title: "Python documentation: argparse"
    url: https://docs.python.org/3/library/argparse.html
---

## Why this matters

Bash is unbeatable for gluing commands together, but it gets painful fast: decimal arithmetic, nested data, real CSV, error handling across many steps, code shared between scripts. Knowing when to switch to Python, and how to do in Python what you did in Bash, keeps automation maintainable.

## Signs you've outgrown Bash

- The script is over 100–200 lines, or has many functions calling each other.
- You need **data structures** beyond simple lists and maps (lists of records, nested JSON you modify).
- You need **floating-point maths**, dates and time zones, or real **CSV, YAML, XML** parsing.
- Errors need careful, different handling at many points.
- It must run on **Windows** too.
- You want proper **unit tests** and libraries (HTTP clients, cloud SDKs, Excel files).

Many teams use a simple rule: shell for short glue and one-liners, Python for anything with real logic.

## Running commands: subprocess

```python
import subprocess

result = subprocess.run(
    ["df", "--output=pcent,target", "/"],     # a list: no shell, no quoting problems
    capture_output=True, text=True, check=True, timeout=10,
)
print(result.stdout.strip())
```

- Pass the command as a **list** of arguments. Avoid `shell=True` with variable input: it brings back every quoting and injection problem of the shell.
- `check=True` raises `CalledProcessError` on a non-zero exit code (like `set -e`); `timeout` prevents hangs.
- Often you don't need a command at all: Python has `shutil.disk_usage`, `os.listdir`, `shutil.copy2`, `tarfile`, `zipfile` and more.

## A Python version of a shell task

Summarise `orders.csv` (lesson 3.2), including a customer name with a comma, which broke the awk version:

```python
# file: summary.py
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

path = Path("orders.csv")
spent: dict[str, Decimal] = defaultdict(Decimal)

with path.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        spent[row["customer"]] += int(row["qty"]) * Decimal(row["price"])

for customer, total in sorted(spent.items(), key=lambda kv: kv[1], reverse=True):
    print(f"{customer:<20} {total:>9.2f}")

big_logs = [p.name for p in Path("logs").glob("*.log") if p.stat().st_size > 10]
print("logs over 10 bytes:", sorted(big_logs))
```

```text
ali                     297.80
Petrov, Ivan            149.00
mati                     29.90
logs over 10 bytes: ['app.log']
```

- `csv.DictReader` handles quoted fields such as `"Petrov, Ivan"` correctly.
- `Decimal` gives exact money arithmetic.
- `pathlib.Path` handles paths, globbing and file information, on Linux, macOS and Windows alike.

## Command-line interfaces

`argparse` gives you options, defaults, validation and `--help` for free:

```python
import argparse

parser = argparse.ArgumentParser(description="Compress old log files.")
parser.add_argument("directory")
parser.add_argument("-d", "--days", type=int, default=7, help="age in days (default 7)")
parser.add_argument("-n", "--dry-run", action="store_true", help="show what would happen")
args = parser.parse_args()
```

Logging with the `logging` module, exit codes with `sys.exit(1)`, and tests with `pytest` follow the same principles as in Bash (lessons 4.1–4.3), with less effort.

## Mixing both

It's fine to combine: a small shell wrapper sets up the environment and calls a Python script, or a Python script calls a few trusted commands with `subprocess`. Schedule Python scripts with cron or systemd timers exactly like shell scripts, using the full path to the virtual environment's Python (`/opt/tool/.venv/bin/python /opt/tool/main.py`).

## Common mistakes

- **Rewriting perfect one-liners in 50 lines of Python.**
- **Keeping a 500-line Bash script** because "it's already written".
- **`subprocess.run(f"rm {path}", shell=True)`** with user input.
- **Ignoring return codes** in Python (forgetting `check=True`).

## Try it

1. Rewrite `ls logs/*.log | wc -l` in Python with `pathlib`.
2. Which would you choose, and why? (a) Restart a service if a health URL fails. (b) Merge three CSV exports, convert currencies with rates from an API and produce an Excel report.

Possible answers: 1. `print(len(list(Path("logs").glob("*.log"))))`. 2. (a) A short shell script (curl, systemctl) is perfect. (b) Python: CSV parsing, decimal maths, JSON from an API and Excel output (for example with openpyxl) are all far easier there.

## Summary

- Switch to Python for long scripts, real data structures, decimals, structured formats, cross-platform needs and testing.
- `subprocess.run([...], check=True, timeout=…)` runs commands safely without a shell.
- `pathlib`, `csv`, `json`, `Decimal`, `argparse` and `logging` replace fragile shell code.
- Combine both where it makes sense, and schedule Python the same way.

## Key terms

- **subprocess:** Python's module for running external commands.
- **pathlib:** Python's object-oriented file path library.
- **argparse:** Python's command-line argument parser.
- **Shell injection:** Running unintended commands because input was passed to a shell.
