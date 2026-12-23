---
title: Fix an application's slow queries
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Write (or use) a small web or command-line application with an ORM (Django, SQLAlchemy, Prisma, Hibernate…) over the dataset from the previous task.

1. Implement a list page with related data in a naive way and log the SQL queries per request; show the N+1 pattern and its total time.
2. Fix it with joins or eager loading and show the new query count and time.
3. Implement OFFSET pagination and keyset pagination for a large list; measure page 1, page 1 000 and page 50 000 for each.
4. Find and fix two non-sargable conditions in your queries.
5. Write a window-function query that replaces a loop or self-join in your code.

## What to hand in

A link to the code and a text answer with query logs, timings and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| N+1 demonstrated and fixed | 6 |
| Pagination comparison | 5 |
| Non-sargable conditions fixed | 4 |
| Window function rewrite | 5 |
