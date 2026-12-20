---
title: Grade report formatter
kind: homework
submit: [link, text]
points: 15
minutes: 90
---

## Task

Write a C++ program that reads lines like `Anna 87` (name and score) from standard input until end of file, then prints a formatted table using `std::format`: name left-aligned in 12 characters, score right-aligned in 5, and a letter grade (A ≥ 90, B ≥ 75, C ≥ 60, otherwise F). After the table, print the class average with one decimal place and the highest scorer.

Requirements: use `std::string`, `std::vector` and a struct; skip and count invalid lines (missing score, non-numeric score, score outside 0–100); compile with `-std=c++23 -Wall -Wextra` with no warnings.

## What to hand in

A link to the code (GitHub or a gist) and a text answer with a sample input, the program's output and the exact compile command.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct parsing and grades | 5 |
| Invalid lines handled and counted | 4 |
| Clean `std::format` table and summary | 4 |
| No warnings, readable code | 2 |
