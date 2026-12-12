---
title: Design a data layer that grows
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

A multi-tenant school management SaaS stores students, classes, grades and attendance for 3,000 schools (sizes from 200 to 60,000 students), growing 40% a year.

1. Choose the database(s) and justify them with access patterns.
2. Design replication: how many replicas, synchronous or asynchronous, failover, and how you handle replication lag for teachers entering grades.
3. Choose a partition key and explain how you'd handle the largest schools and future resharding.
4. Decide the consistency requirement for each data type (grades, attendance, timetables, analytics).
5. Implement a consistent-hashing ring (adapting the lesson's code) with virtual nodes, assign the 3,000 schools weighted by size, and show how load spreads across 4 nodes and what moves when a 5th is added.

## What to hand in

A link to your code and a text answer (1–2 pages) covering steps 1–4 with a diagram, and the output of step 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Database choice justified by access patterns | 4 |
| Replication and lag handling | 4 |
| Partition key, large tenants and resharding | 5 |
| Consistency per data type | 3 |
| Consistent hashing experiment and interpretation | 4 |
