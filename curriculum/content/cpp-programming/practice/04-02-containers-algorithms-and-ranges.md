---
title: Log analysis with algorithms
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Write a program that reads a web server log where each line is `timestamp method path status ms` (create at least 50 lines of sample data). Using standard algorithms and ranges, with no hand-written search or sort loops, report:

1. The number of requests per status code (sorted by code).
2. The five slowest requests.
3. The error rate (status ≥ 500) as a percentage.
4. The median and 95th-percentile response time (`std::ranges::nth_element` or sort).
5. The most requested path.

## What to hand in

A link to the code and sample data, and a text answer with the output and a sentence on which container you used for each report and why.

## How it's graded

| Criterion | Points |
| --- | --- |
| All five reports correct | 7 |
| Idiomatic algorithms, ranges and projections | 5 |
| Container choices explained | 3 |
