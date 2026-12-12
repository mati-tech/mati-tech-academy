---
title: sed and awk
module: 3
position: 2
minutes: 30
objectives:
  - Substitute, delete and print lines with sed
  - Edit configuration files in place safely
  - Select and compute on columns with awk
  - Produce summaries and reports with awk
skills: [text-processing]
sources:
  - title: "GNU sed manual"
    url: https://www.gnu.org/software/sed/manual/sed.html
  - title: "The GNU Awk User's Guide"
    url: https://www.gnu.org/software/gawk/manual/gawk.html
---

## Why this matters

Finding lines is half the job; the other half is changing and summarising them: replace a setting in 50 config files, strip a column from a CSV, add up bytes per user from a log. `sed` edits text streams; `awk` processes columns and does arithmetic. Together they handle most text jobs without writing a full program.

## sed: stream editing

`sed` reads input line by line, applies commands and prints the result.

```bash
sed 's/old/new/' file          # replace the first "old" on each line
sed 's/old/new/g' file         # replace every occurrence
sed -E 's/user=([a-z]+)/user=<\1>/' file   # groups: \1 is the first ( )
sed -n '2,4p' file             # print only lines 2 to 4
sed '/^#/d' file               # delete comment lines
sed '/^$/d' file               # delete empty lines
```

Example on a config file, created first:

```bash
printf '# app settings\nport=8080\nhost=127.0.0.1\n\ndebug=true\n' > app.conf
sed -e '/^#/d' -e '/^$/d' -e 's/^debug=true$/debug=false/' app.conf
```

```text
port=8080
host=127.0.0.1
debug=false
```

By default sed only **prints** the changed text. To change the file itself, use `-i` (in place), ideally keeping a backup:

```bash
sed -i.bak 's/^port=.*/port=9090/' app.conf   # edits app.conf, saves app.conf.bak
```

Any character can delimit the `s` command, useful for paths: `sed 's|/var/www|/srv/www|g'`. Test the command without `-i` first, and keep config files in Git or back them up.

## awk: columns and calculations

`awk` splits each line into **fields**, `$1`, `$2`, … (`$0` is the whole line, `NF` the number of fields, `NR` the line number), and runs `pattern { action }` for matching lines.

A sample CSV of orders:

```bash
printf 'date,customer,product,qty,price\n2026-12-01,ali,lamp,2,29.90\n2026-12-01,sara,desk,1,149.00\n2026-12-02,ali,chair,4,59.50\n2026-12-03,mati,lamp,1,29.90\n' > orders.csv
```

```bash
awk -F, 'NR > 1 { print $2, $3 }' orders.csv                  # customer and product, skip header
awk -F, 'NR > 1 && $4 >= 2' orders.csv                        # orders with qty >= 2
awk -F, 'NR > 1 { total += $4 * $5 } END { printf "total: %.2f\n", total }' orders.csv
awk -F, 'NR > 1 { spent[$2] += $4 * $5 } END { for (c in spent) printf "%s %.2f\n", c, spent[c] }' orders.csv | sort
```

```text
--- customer, product
ali lamp
sara desk
ali chair
mati lamp
--- qty >= 2
2026-12-01,ali,lamp,2,29.90
2026-12-02,ali,chair,4,59.50
--- total
total: 476.70
--- per customer
ali 297.80
mati 29.90
sara 149.00
```

- `-F,` sets the field separator (default: spaces and tabs).
- `END { … }` runs after the last line; `BEGIN { … }` before the first.
- awk does **decimal arithmetic**, unlike Bash, and has associative arrays (`spent[$2]`).
- `printf` formats numbers.

Note: these simple CSV commands break on quoted fields containing commas (`"Moscow, Russia"`). For real CSV files, use a proper parser such as Python's `csv` module (lesson 6.1) or a CSV tool like `mlr` or `csvkit`.

## Common mistakes

- **Using `sed -i` without testing** the expression first.
- **Greedy `.*`** matching more than intended: `s/<.*>//` removes everything from the first `<` to the last `>`.
- **Double quotes around awk programs**, letting the shell replace `$1`: use single quotes.
- **Parsing complex CSV or JSON with sed/awk**: use real parsers.

## Try it

1. With sed, change `host=127.0.0.1` to `host=0.0.0.0` in `app.conf`, printing the result without editing the file.
2. With awk, print the number of units sold per product from `orders.csv`.

Possible answers: 1. `sed 's/^host=127\.0\.0\.1$/host=0.0.0.0/' app.conf`. 2. `awk -F, 'NR > 1 { units[$3] += $4 } END { for (p in units) print p, units[p] }' orders.csv` gives chair 4, desk 1, lamp 3 (in some order; pipe to `sort` for a stable order).

## Summary

- sed substitutes (`s///g`), deletes (`/pattern/d`) and prints ranges (`-n '2,4p'`); `-i.bak` edits files with a backup.
- awk splits lines into fields, filters with patterns, computes with decimals and sums with arrays in `END`.
- Use single quotes, test before editing in place, and use real parsers for complex formats.

## Key terms

- **Stream editor:** A tool that transforms text as it flows through.
- **Substitution:** Replacing text matching a pattern.
- **Field:** A column of a line, split by a separator.
- **NR / NF:** awk's current line number / number of fields.
- **In-place editing:** Changing a file directly instead of printing the result.
