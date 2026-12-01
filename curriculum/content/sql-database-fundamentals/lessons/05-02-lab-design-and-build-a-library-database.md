---
title: "Lab: design and build a library database"
module: 5
position: 2
minutes: 120
objectives:
  - Turn written requirements into an ERD and a normalized schema
  - Enforce business rules with keys, CHECK constraints and a partial unique index
  - Answer real questions with joins, aggregation and subqueries
  - Make a change safely in a transaction, save a view, and back up the database
skills: [database-design, sql-querying, sql-data-changes, database-performance-security]
sources:
  - title: "PostgreSQL documentation: Partial Indexes"
    url: https://www.postgresql.org/docs/current/indexes-partial.html
  - title: "PostgreSQL documentation: Aggregate Expressions (FILTER)"
    url: https://www.postgresql.org/docs/current/sql-expressions.html#SYNTAX-AGGREGATES
  - title: "PostgreSQL documentation: pg_dump"
    url: https://www.postgresql.org/docs/current/app-pgdump.html
---

## Why this matters

This lab takes you through a whole small project, the way it happens at work: requirements, design, build, load, query, protect. You'll use every module of the course. Work in your own database (`CREATE DATABASE library;` then `\c library`), and keep all your SQL in a file, `library.sql`, so you can rebuild everything at any time.

## Step 1: The requirements

> A neighbourhood library lends books to its members. Members register with a name and an email (no two members share an email); the library records when they joined. The library has **titles** (a title, an author and the publication year) and owns one or more physical **copies** of each title. Each copy's condition is good, worn or damaged; damaged copies aren't lent. A member borrows a copy on a date and must return it by a due date, normally two weeks later. The library needs to know which copies are out, which loans are overdue, and which titles are popular. **A copy can't be lent to two people at the same time.**

## Step 2: Design (20 minutes)

Before reading on, take a sheet of paper or draw.io and:

1. List the entities and their attributes.
2. Draw the relationships with crow's foot notation, and mark each as one-to-many or many-to-many.
3. Decide where each business rule will be enforced.

Then compare with our design:

```text
 MEMBERS ──< LOANS >── COPIES >── TITLES
 member_id   loan_id     copy_id    title_id
 name        copy_id     title_id   title
 email       member_id   condition  author
 joined_on   loaned_on              published
             due_on
             returned_on
```

- **Title vs copy:** "Frankenstein" is one title; the library might own three copies. Mixing them in one table would repeat the title, author and year for every copy (a 3NF problem).
- **Loans** connect members and copies: a member has many loans over time, and a copy is lent many times. It's the junction table of a many-to-many relationship, with its own attributes (the dates).
- `returned_on` is NULL while the copy is out. That one column tells us everything about which loans are open.

## Step 3: Build the schema (20 minutes)

```sql
CREATE TABLE members (
  member_id integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  name      text NOT NULL,
  email     text NOT NULL UNIQUE,
  joined_on date NOT NULL DEFAULT current_date
);

CREATE TABLE titles (
  title_id  integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  title     text NOT NULL,
  author    text NOT NULL,
  published integer CHECK (published BETWEEN 1400 AND 2100)
);

CREATE TABLE copies (
  copy_id   integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  title_id  integer NOT NULL REFERENCES titles (title_id),
  condition text NOT NULL DEFAULT 'good' CHECK (condition IN ('good', 'worn', 'damaged'))
);

CREATE TABLE loans (
  loan_id     integer PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  copy_id     integer NOT NULL REFERENCES copies (copy_id),
  member_id   integer NOT NULL REFERENCES members (member_id),
  loaned_on   date NOT NULL,
  due_on      date NOT NULL,
  returned_on date,
  CHECK (due_on > loaned_on),
  CHECK (returned_on IS NULL OR returned_on >= loaned_on)
);

CREATE UNIQUE INDEX loans_one_open_loan_per_copy ON loans (copy_id) WHERE returned_on IS NULL;
CREATE INDEX loans_member_idx ON loans (member_id);
```

How each business rule is enforced:

| Rule | Enforced by |
| --- | --- |
| Unique member emails | `UNIQUE` on `members.email` |
| Condition is good, worn or damaged | `CHECK (condition IN (...))` |
| A loan's due date is after its start; returns can't happen before loans | Two table `CHECK` constraints on `loans` |
| Every loan is for a real copy and a real member | Foreign keys |
| **A copy can't be lent twice at the same time** | The **partial unique index** `loans_one_open_loan_per_copy` |

The last one is new. A normal `UNIQUE (copy_id)` would allow each copy to be lent only once **ever**. A **partial index** applies only to the rows matching its `WHERE`: among loans that are still open (`returned_on IS NULL`), each `copy_id` may appear only once. Returned loans don't count. The rule lives in the database, so no bug in any app can break it.

`loans_member_idx` indexes the foreign key we'll use to look up "this member's loans" (module 4).

## Step 4: Load data (10 minutes)

```sql
INSERT INTO members (name, email, joined_on) VALUES
  ('Asel Nurlanovna', 'asel@example.com', '2026-01-10'),
  ('Ben Carter', 'ben@example.com', '2026-02-02'),
  ('Chiara Bianchi', 'chiara@example.com', '2026-03-15'),
  ('Dmitri Volkov', 'dmitri@example.com', '2026-04-01');

INSERT INTO titles (title, author, published) VALUES
  ('Pride and Prejudice', 'Jane Austen', 1813),
  ('Things Fall Apart', 'Chinua Achebe', 1958),
  ('Frankenstein', 'Mary Shelley', 1818),
  ('War and Peace', 'Leo Tolstoy', 1869);

INSERT INTO copies (title_id, condition) VALUES
  (1, 'good'), (1, 'worn'), (2, 'good'), (3, 'good'), (3, 'damaged'), (4, 'good');

INSERT INTO loans (copy_id, member_id, loaned_on, due_on, returned_on) VALUES
  (1, 1, '2026-05-01', '2026-05-15', '2026-05-14'),
  (3, 1, '2026-05-20', '2026-06-03', NULL),
  (4, 2, '2026-05-25', '2026-06-08', '2026-06-10'),
  (1, 3, '2026-06-01', '2026-06-15', NULL),
  (6, 2, '2026-06-05', '2026-06-19', NULL),
  (2, 2, '2026-06-08', '2026-06-22', NULL);
```

Now test the rules: each of these must **fail**. Copy 1 is already out with Chiara:

```sql
INSERT INTO loans (copy_id, member_id, loaned_on, due_on)
VALUES (1, 4, '2026-06-16', '2026-06-30');
```

```text
ERROR:  duplicate key value violates unique constraint "loans_one_open_loan_per_copy"
DETAIL:  Key (copy_id)=(1) already exists.
```

And a loan due before it starts:

```sql
INSERT INTO loans (copy_id, member_id, loaned_on, due_on)
VALUES (5, 4, '2026-06-16', '2026-06-10');
```

```text
ERROR:  new row for relation "loans" violates check constraint "loans_check"
```

## Step 5: Answer the librarian's questions (40 minutes)

We pretend today is **16 June 2026** and write that date into the queries, so your results match ours. (In real use you'd write `current_date`.) Two answers are given as worked examples; write the rest yourself and check against the expected results.

**Q1. Which copies are on loan right now, and who has them?** (worked example)

```sql
SELECT t.title, m.name, l.loaned_on, l.due_on
FROM loans l
JOIN copies c  ON c.copy_id = l.copy_id
JOIN titles t  ON t.title_id = c.title_id
JOIN members m ON m.member_id = l.member_id
WHERE l.returned_on IS NULL
ORDER BY l.due_on;
```

```text
        title        |      name       | loaned_on  |   due_on
---------------------+-----------------+------------+------------
 Things Fall Apart   | Asel Nurlanovna | 2026-05-20 | 2026-06-03
 Pride and Prejudice | Chiara Bianchi  | 2026-06-01 | 2026-06-15
 War and Peace       | Ben Carter      | 2026-06-05 | 2026-06-19
 Pride and Prejudice | Ben Carter      | 2026-06-08 | 2026-06-22
```

**Q2. How many copies of each title are available to lend?** (worked example) A copy is available if it has no open loan and isn't damaged. `FILTER (WHERE ...)` makes an aggregate count only some rows of the group:

```sql
SELECT t.title,
       count(c.copy_id) AS copies,
       count(c.copy_id) FILTER (WHERE l.loan_id IS NULL AND c.condition <> 'damaged') AS available
FROM titles t
JOIN copies c ON c.title_id = t.title_id
LEFT JOIN loans l ON l.copy_id = c.copy_id AND l.returned_on IS NULL
GROUP BY t.title_id, t.title
ORDER BY t.title;
```

```text
        title        | copies | available
---------------------+--------+-----------
 Frankenstein        |      2 |         1
 Pride and Prejudice |      2 |         0
 Things Fall Apart   |      1 |         0
 War and Peace       |      1 |         0
```

Note the open-loan condition is in the `ON` of the LEFT JOIN, not in `WHERE` (module 2).

Now your turn:

- **Q3.** Which loans are overdue on 16 June 2026, and by how many days? Expected: Asel (Things Fall Apart, 13 days) and Chiara (Pride and Prejudice, 1 day).
- **Q4.** How many times has each title been borrowed in total, most popular first? Expected: Pride and Prejudice 3, then the other three titles with 1 each.
- **Q5.** Which members have never borrowed anything? Expected: Dmitri Volkov.
- **Q6.** Which member has the most loans open right now? Expected: Ben Carter, with 2.
- **Q7.** On average, how many days early or late were returned books brought back? (Returned loans only: `returned_on - due_on`.) Expected: 0.50, meaning half a day late on average.

## Step 6: Lend and return safely (15 minutes)

Lending a copy of Frankenstein (title 3) to Dmitri means: find an available copy, then create the loan. Do it in a transaction:

```sql
BEGIN;
SELECT c.copy_id
FROM copies c
WHERE c.title_id = 3 AND c.condition <> 'damaged'
  AND NOT EXISTS (SELECT 1 FROM loans l WHERE l.copy_id = c.copy_id AND l.returned_on IS NULL)
LIMIT 1;

INSERT INTO loans (copy_id, member_id, loaned_on, due_on)
VALUES (4, 4, DATE '2026-06-16', DATE '2026-06-16' + 14)
RETURNING loan_id, due_on;
COMMIT;
```

The `SELECT` finds copy 4; the `INSERT` uses it. If two librarians lend the same copy at the same moment, the partial unique index makes the second `INSERT` fail instead of creating a double loan. The database protects the rule even in a race.

Returning is a single `UPDATE`. The `AND returned_on IS NULL` makes sure you don't accidentally overwrite an earlier return date:

```sql
UPDATE loans SET returned_on = DATE '2026-06-17'
WHERE loan_id = 2 AND returned_on IS NULL;
```

## Step 7: A view and a backup (15 minutes)

The librarian wants a daily list of overdue loans, with emails for reminders. Save it as a view that uses the real `current_date`:

```sql
CREATE VIEW overdue_loans AS
SELECT m.name, m.email, t.title, l.due_on,
       current_date - l.due_on AS days_overdue
FROM loans l
JOIN copies c  ON c.copy_id = l.copy_id
JOIN titles t  ON t.title_id = c.title_id
JOIN members m ON m.member_id = l.member_id
WHERE l.returned_on IS NULL AND l.due_on < current_date;

SELECT name, title, due_on FROM overdue_loans ORDER BY due_on;
```

Because the sample dates are in mid-2026, every open loan will show as overdue on the day you run this; with real data it's exactly the reminder list.

Finally, back up the database from your terminal (not inside psql) and prove the backup works by restoring it into a new database:

```bash
pg_dump library > library-backup.sql
createdb library_restore
psql -d library_restore -f library-backup.sql
psql -d library_restore -c "SELECT count(*) FROM loans;"
```

The restore prints a few `set_config` and `setval` results; that's normal, and the final count should be 6 or 7 depending on whether you did step 6. (On Windows, run these in the folder where PostgreSQL's `bin` tools are, or use pgAdmin's Backup and Restore dialogs. Add `-U postgres` if you connect as that user.)

## Check your work

- [ ] `library.sql` rebuilds the schema and data from scratch without errors.
- [ ] Both rule-breaking inserts in step 4 fail with the expected errors.
- [ ] Q3–Q7 match the expected results.
- [ ] The lending transaction and the return update work.
- [ ] The `overdue_loans` view exists, and the backup restores.

## Summary

- A project goes requirements → ERD → schema with constraints → data → queries → safe changes → views and backups.
- Separate titles from physical copies; loans form the junction between members and copies.
- A partial unique index enforces "only one open loan per copy" for every application and every race.
- `FILTER (WHERE ...)` counts a subset within a group; fixed dates make results reproducible while you test.
- `pg_dump` backs up a database; restoring it into a new database proves the backup works.

## Key terms

- **Partial index:** An index that covers only the rows matching its WHERE condition.
- **FILTER clause:** Limits which rows an aggregate function counts within each group.
- **Business rule:** A requirement of the organisation, such as "a copy can't be lent twice at once", ideally enforced by the database.
- **pg_dump:** PostgreSQL's tool for writing a database's structure and data to a backup file.
