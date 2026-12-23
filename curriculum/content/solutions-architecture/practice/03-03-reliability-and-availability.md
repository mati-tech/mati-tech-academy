---
title: Capacity, availability and cost model
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

For a solution of your choice (or the one from earlier tasks), build a small model in Python or a spreadsheet.

1. Estimate load from business numbers: average, daily peak and the biggest spike; convert to requests per second and concurrency with Little's law; estimate database reads and writes with and without caching.
2. Draw the request path and compute end-to-end availability for a single-instance design and an improved design; identify remaining single points of failure.
3. Propose an SLO and error budget and explain what happens when the budget is spent.
4. Estimate monthly cloud cost for the improved design using a provider's pricing calculator, listing the main cost drivers.

## What to hand in

A repository or spreadsheet link and a text summary with numbers, assumptions and conclusions.

## How it's graded

| Criterion | Points |
| --- | --- |
| Load and capacity estimate | 4 |
| Availability analysis | 4 |
| SLO and error budget | 3 |
| Cost estimate | 4 |
