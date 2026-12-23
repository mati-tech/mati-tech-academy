---
title: Design a constrained schema
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

Design a PostgreSQL schema for a clinic booking system: patients, doctors, specialities, rooms, appointments and payments.

1. Draw the entity–relationship diagram and normalise to 3NF; explain one place where you'd deliberately denormalise and how you'd keep it consistent.
2. Write the DDL with primary keys, foreign keys (with justified ON DELETE rules), NOT NULL, UNIQUE, CHECK and an EXCLUDE constraint preventing overlapping appointments for the same doctor.
3. Choose data types carefully (money, times, identifiers) and explain your choices.
4. Write at least six INSERT statements that should fail, run them, and show each error.

## What to hand in

A link to the SQL file and a text answer with the diagram, explanations and error output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Normalised design with justified denormalisation | 4 |
| Complete, correct constraints | 6 |
| Sensible data types | 2 |
| Failing inserts demonstrated | 3 |
