---
title: Design a database for a sports club
kind: homework
submit: [file, text]
points: 20
minutes: 60
---

## Task

A sports club currently keeps everything in this spreadsheet:

| Member | Member email | Phone | Team | Coach | Coach phone | Training day | Hall | Monthly fee |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ali Karimov | ali@example.com | 555-0101 | U16 Football | Erlan Sadykov | 555-0200 | Tuesday | Hall A | 30 |
| Ali Karimov | ali@example.com | 555-0101 | U16 Football | Erlan Sadykov | 555-0200 | Thursday | Hall A | 30 |
| Maya Chen | maya@example.com | 555-0102 | U16 Football | Erlan Sadykov | 555-0200 | Tuesday | Hall A | 30 |
| Maya Chen | maya@example.com | 555-0102 | Volleyball Girls | Dana Ospanova | 555-0300 | Friday | Hall B | 25 |
| Jon Weber | jon@example.com | 555-0103 | Volleyball Girls | Dana Ospanova | 555-0300 | Friday | Hall B | 25 |

1. List the **anomalies** this sheet can cause: one example each of an update, an insert and a delete anomaly.
2. Identify the **entities**, their **attributes** and the **relationships** with their cardinality. (Hint: a member can be in several teams; a team trains several times a week; each team has one coach.)
3. Draw an **ERD** in crow's foot notation (draw.io, dbdiagram.io, pgAdmin or a clear photo of paper).
4. Write the `CREATE TABLE` statements for a design in **third normal form**, with keys and sensible constraints (fees can't be negative; training days are real weekdays).
5. Load the spreadsheet's data into your tables and write a query that rebuilds the original sheet with joins.

## What to hand in

Your anomaly examples, entity list, ERD image, SQL file with the tables and inserts, and the rebuilding query with its result.

## How it's graded

| Criterion | Points |
| --- | --- |
| Three correct anomaly examples | 3 |
| Entities, attributes and relationships with correct cardinality | 4 |
| Clear ERD in crow's foot notation | 4 |
| Tables in 3NF with keys, foreign keys and constraints | 6 |
| Data loaded and the original sheet rebuilt with joins | 3 |
