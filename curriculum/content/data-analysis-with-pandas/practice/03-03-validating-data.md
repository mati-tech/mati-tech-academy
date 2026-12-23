---
title: Clean a messy dataset
kind: homework
submit: [link, text]
points: 20
minutes: 300
---

## Task

Take a messy dataset (a survey export, a scraped price list, a CRM export, or the provided "dirty orders" file) and produce a clean, validated version:

1. Declare placeholders as missing; report missing values per column and decide, per column, to leave, drop, fill or flag, with reasons.
2. Find and resolve duplicates by a defined key, keeping the right version.
3. Standardise at least two text columns with a mapping table and list unmapped values.
4. Parse numbers and dates explicitly, reviewing every value that failed.
5. Write at least six validation rules, report violations per rule, quarantine failing rows and detect outliers with a robust method.
6. Keep a cleaning log with row counts after each step.

## What to hand in

A link to the code (functions, not only notebook cells) and the cleaning log as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Missing data decisions | 4 |
| Duplicates | 3 |
| Standardisation with mapping table | 4 |
| Explicit parsing with review | 3 |
| Validation rules and outliers | 4 |
| Cleaning log | 2 |
