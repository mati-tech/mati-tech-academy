---
title: Grade book from a CSV file
kind: homework
submit: [text, file]
points: 20
minutes: 60
---

## Task

Create `grades.csv` with this content (it contains some problems on purpose):

```text
name,math,physics,english
Anna,87,92,78
Ivan,65,,70
Olga,95,88,91
Petr,abc,75,80
Maria,72,68,85
```

Write `gradebook.py` that:

1. Reads `grades.csv` with `csv.DictReader`. If the file doesn't exist, prints a clear message and stops without a traceback.
2. For each student, calculates the average of the marks that are valid numbers. Skip empty or invalid marks, and print a warning naming the student and the subject (for example `Warning: Petr has an invalid math mark 'abc'`).
3. Prints a report with each student's average to 1 decimal place, sorted from the highest average to the lowest.
4. Prints the average of each subject (using only valid marks).
5. Saves the report to `report.txt`.

Use at least three functions (for example `load_rows`, `student_average`, `save_report`) and include at least two asserts testing `student_average`.

## What to hand in

Your `gradebook.py`, the console output and the contents of `report.txt`.

## How it's graded

| Criterion | Points |
| --- | --- |
| Reads the CSV and handles a missing file cleanly | 4 |
| Skips empty and invalid marks with clear warnings | 5 |
| Student averages correct and sorted | 4 |
| Subject averages correct | 3 |
| Report saved to report.txt | 2 |
| At least three functions, with asserts | 2 |

## Hints

Expected student averages: Olga 91.3, Anna 85.7, Petr 77.5, Maria 75.0, Ivan 67.5. Subject averages: math 79.8, physics 80.8, english 80.8.
