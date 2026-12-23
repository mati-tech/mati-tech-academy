---
title: Concurrency under load
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Build a small "ticket booking" service (any language) over PostgreSQL where many clients try to book a limited number of seats concurrently.

1. Write a naive version (read available seats, then book) and run 50 concurrent clients; show overbooking or lost updates.
2. Fix it three ways and compare correctness and throughput: an atomic conditional UPDATE, `SELECT … FOR UPDATE`, and serializable isolation with retries.
3. Implement a job queue table processed by 4 workers with `FOR UPDATE SKIP LOCKED`; show that no job is processed twice.
4. Create a deadlock deliberately, show the error and the log entry, then fix the code by ordering locks.

## What to hand in

A link to the code and a text answer with results, throughput numbers and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Anomaly demonstrated | 4 |
| Three correct fixes compared | 7 |
| Correct SKIP LOCKED queue | 5 |
| Deadlock shown and fixed | 4 |
