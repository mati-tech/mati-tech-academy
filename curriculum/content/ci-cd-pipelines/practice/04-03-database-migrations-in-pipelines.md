---
title: Zero-downtime schema changes
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Using an application with PostgreSQL and a migration tool (Alembic, Flyway, Prisma, Django or similar):

1. Seed a table with at least 2 million rows.
2. Run migrations as a dedicated pipeline step (or job) before deploying the application, never from app start-up.
3. Add a migration linter (for example `squawk` for PostgreSQL) to CI and show it flagging a dangerous migration (such as a non-concurrent index or adding a NOT NULL column with a full rewrite).
4. Rewrite that migration safely: `CREATE INDEX CONCURRENTLY`, `NOT VALID` then `VALIDATE`, `lock_timeout`.
5. Write a batched backfill job and show it running without long locks while a load generator keeps reading and writing the table (measure query latency during the backfill).
6. Plan the full expand-and-contract sequence for splitting `customers.address` into `street`, `city` and `postal_code`, listing each deployment.

## What to hand in

A link to the repository and a text answer with linter output, timings and latency measurements, and your expand-and-contract plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Migrations as a dedicated step | 3 |
| Linter catching a dangerous migration | 3 |
| Safe rewrite with concurrency, NOT VALID and lock_timeout | 5 |
| Batched backfill with measured impact | 5 |
| Sound expand-and-contract plan | 4 |
