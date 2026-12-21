---
title: Design a joiner–mover–leaver process
kind: homework
submit: text
points: 15
minutes: 90
---

## Task

For a company of about 150 people (pick a real type of organisation: a clinic, a software company, a retail chain), design its identity lifecycle:

1. Name the authoritative sources for employees, contractors and service accounts.
2. Define birthright access for three roles.
3. Describe exactly what happens, automatically and manually, for a joiner, a mover and a leaver (including an urgent termination), with timings.
4. List the daily automated checks you would run (orphaned, stale, leaver-still-enabled, ownerless service accounts) and who receives the results.

## What to hand in

A text answer (a table or diagram is welcome) covering all four parts.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear sources of truth | 3 |
| Sensible birthright access | 3 |
| Complete JML steps with timings, including session revocation | 6 |
| Useful automated checks | 3 |
