---
title: Sales report from a CSV file
kind: homework
submit: [file, text]
points: 20
minutes: 60
---

## Task

A small shop exports its sales as a text file, `sales.csv`, with one sale per line in the form `product,quantity,price_kopecks`:

```text
Gel pen,3,3500
Notebook A5,1,12000
Gel pen,2,3500
Stapler,1,45000
broken line
Ruler 30 cm,4,6000
```

Write `report.c`, which:

1. Opens `sales.csv`, reporting a clear error with `perror` and exiting with `EXIT_FAILURE` if it can't.
2. Reads it line by line with `fgets`. Split each line with `sscanf(line, "%63[^,],%d,%ld", ...)`, where `%63[^,]` reads up to 63 characters that aren't commas. Lines that don't give all three fields go to `stderr` as warnings with their line numbers and are skipped.
3. Adds up the quantity and the revenue (quantity × price) for each product. Keep up to 100 different products in an array of structs.
4. Writes `report.txt`, a table with one row per product (name, total quantity, revenue in rubles with two decimals) and a final total, then prints "Report written to report.txt".
5. Checks `fclose` on the output file and closes every file on every path.

## What to hand in

- `report.c`.
- Your `report.txt` for the sample data above, and what your program printed to the screen.

## How it's graded

| Criterion | Points |
| --- | --- |
| Files opened, checked and closed correctly, with perror and exit codes | 5 |
| Lines parsed safely with field widths; bad lines reported with line numbers | 5 |
| Totals per product correct (money kept in kopecks) | 6 |
| Neat report file with a correct total | 4 |

## Hints

For the sample data, the gel pens total 5 items and 175.00 rubles, and the overall revenue is 985.00 rubles. Print kopecks as rubles with `%ld.%02ld` and the values `revenue / 100` and `revenue % 100`.
