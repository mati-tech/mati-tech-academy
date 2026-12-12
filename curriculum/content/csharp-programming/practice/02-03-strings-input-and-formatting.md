---
title: A robust console receipt printer
kind: homework
submit: text
points: 15
minutes: 90
---

## Task

Write a console program for a small shop:

1. Read item lines in the form `name;quantity;unit price` until an empty line, using `TryParse` with `CultureInfo.InvariantCulture`; reject invalid lines with a clear message and keep going.
2. Ask for a discount code; a switch expression maps known codes to percentages.
3. Print an aligned receipt: name, quantity, unit price, line total, subtotal, discount, VAT (20%) and total, all with `decimal` and two decimals.
4. Print the date in ISO format and the total also formatted for one other culture of your choice.
5. Split the code into small methods (reading, calculating, printing).

## What to hand in

A text answer with the code and two sample runs (one including invalid input).

## How it's graded

| Criterion | Points |
| --- | --- |
| Safe input parsing with clear errors | 4 |
| Correct decimal calculations | 4 |
| Well-formatted, culture-aware output | 4 |
| Clean decomposition into methods | 3 |
