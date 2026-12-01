---
title: Build tables for a course platform
kind: lab
submit: text
points: 15
minutes: 45
---

## Task

A small online school needs three tables. Write the `CREATE TABLE` statements in a new database (or in `bookshop`), then prove your constraints work.

**students:** an ID, a full name (required), an email (required and unique), a country code of exactly 2 letters (optional), and the date they signed up (today by default).

**courses:** an ID, a title (required and unique), a price in money (0 or more; free courses are allowed), and a level that must be `beginner`, `intermediate` or `advanced`.

**enrollments:** which student is enrolled in which course, the date they enrolled, and an optional final grade from 0 to 100. A student can enrol in many courses and a course has many students, but a student can't enrol in the same course twice. If a course is deleted, its enrollments should be deleted too; a student who has enrollments must not be deletable.

Then:

1. Insert 3 students, 3 courses and 5 enrollments that all succeed.
2. Write **five** inserts or deletes that each break a different rule, and show the error PostgreSQL gives for each.
3. Delete one course and show that its enrollments disappeared.

## What to hand in

Your `CREATE TABLE` statements, all inserts, the five errors and the result of step 3, with one sentence per error saying which rule it tested.

## How it's graded

| Criterion | Points |
| --- | --- |
| Suitable types for every column (including money and dates) | 3 |
| Primary keys, including a correct key or unique rule for enrollments | 3 |
| Foreign keys with the right delete behaviour | 3 |
| NOT NULL, UNIQUE, CHECK and DEFAULT used as required | 3 |
| Five different rules shown failing, and the cascade shown working | 3 |
