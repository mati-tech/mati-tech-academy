---
title: "Capstone: design, build and document your own database"
kind: capstone
submit: [file, text]
points: 100
minutes: 600
---

## The brief

Choose a real organisation or activity you know, and design and build its database in PostgreSQL. Pick something with at least **five entities** and at least **one many-to-many relationship**. Ideas:

- a medical clinic: patients, doctors, specialities, appointments, prescriptions;
- a school: students, teachers, classes, rooms, enrollments, grades;
- a small online shop: customers, products, categories, orders, order items, reviews;
- an event ticketing service: venues, events, ticket types, customers, bookings;
- a gym: members, trainers, classes, schedules, bookings, memberships.

Don't reuse the bookshop or library from this course.

## Your tasks

### 1. Requirements (10 points)

Write half a page describing the organisation and what it needs to store, in plain language, including at least **five business rules** (for example "a patient can't have two appointments at the same time with the same doctor", "a ticket price can't be negative").

### 2. Design (20 points)

- An ERD in crow's foot notation with every entity, attribute, relationship and cardinality.
- A short explanation of why your design is in third normal form, and of any place where you store something that could look redundant but isn't (like `unit_price` in an order).

### 3. Build (20 points)

A single SQL script, `schema.sql`, that creates all tables with suitable types, primary and foreign keys, `NOT NULL`, `UNIQUE`, `CHECK` and `DEFAULT` where they belong. Each of your five business rules must be enforced by the database where possible; for any rule that can't be, explain how the application would enforce it.

### 4. Data (10 points)

A script, `data.sql`, that inserts realistic sample data: at least 5 rows in every table and at least 20 in the busiest one, including edge cases (an entity with no related rows, a NULL where allowed). Show that **three** of your rules reject bad data, with the error messages.

### 5. Queries (25 points)

Write **ten** queries that answer questions your organisation would really ask, each with a one-line description and its result. Together they must use:

- at least three joins of three or more tables;
- a LEFT JOIN that finds rows with no match;
- GROUP BY with HAVING;
- a subquery or CTE;
- a CASE expression;
- a date calculation.

Also create one **view** for a report someone would use daily, and one **transaction** for a multi-step action (like booking or ordering), demonstrated both succeeding and failing cleanly.

### 6. Performance and security (10 points)

- Add at least two indexes, explain which queries they serve, and show an `EXPLAIN` plan using one of them.
- Create two roles with different, least-privilege permissions (for example an application role and a read-only reporting role) and show one allowed and one denied action for each.
- Back up your database with `pg_dump` and show that it restores into a new database.

### 7. Reflection (5 points)

In 5–10 sentences: what was hardest to design, what you'd change if the organisation grew to millions of rows, and one thing you'd add next.

## What to hand in

A zip or repository link containing `schema.sql`, `data.sql`, `queries.sql`, `security.sql`, your ERD image, and one document (PDF or link) with the requirements, explanations, query results, error messages, plans and reflection.

## How it's graded

| Section | Points |
| --- | --- |
| 1. Clear requirements with five business rules | 10 |
| 2. Complete ERD and a convincing 3NF explanation | 20 |
| 3. Schema with correct types, keys and constraints enforcing the rules | 20 |
| 4. Realistic data with edge cases; three rules shown rejecting bad data | 10 |
| 5. Ten correct, varied queries; a useful view; a transaction shown succeeding and failing | 25 |
| 6. Indexes with a plan, least-privilege roles, a tested backup | 10 |
| 7. Reflection | 5 |
| **Total** | **100** |
