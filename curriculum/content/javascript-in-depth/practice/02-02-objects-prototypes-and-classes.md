---
title: Model a library system
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Build a small module for a library:

1. A `Book` class (title, author, ISBN validated as 13 digits) and a `Member` class with a private `#loans` field and a limit of 3 loans.
2. A `Library` class that adds books, lends and returns them, and refuses invalid actions with custom error classes (`NotAvailableError`, `LoanLimitError`).
3. Report functions using array methods and a generator: overdue loans, books per author (`Object.groupBy` or `reduce`), and a lazy iterator over available books.
4. Explain where you used inheritance and where you chose composition, and why.
5. Demonstrate it with a script that prints a short scenario.

## What to hand in

A link to the code repository and a text answer with the scenario output and your design explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct classes with private fields and validation | 6 |
| Custom errors used appropriately | 4 |
| Reports with array methods and a generator | 5 |
| Clear design reasoning | 5 |
