---
title: Database migrations in pipelines
module: 4
position: 3
minutes: 30
objectives:
  - Version and run schema migrations automatically
  - Make schema changes backward-compatible with expand and contract
  - Avoid long locks on large tables and plan data backfills
skills: [continuous-delivery]
sources:
  - title: "Martin Fowler / Pramod Sadalage: Evolutionary Database Design"
    url: https://martinfowler.com/articles/evodb.html
  - title: "Alembic documentation"
    url: https://alembic.sqlalchemy.org/en/latest/
  - title: "PostgreSQL documentation: ALTER TABLE"
    url: https://www.postgresql.org/docs/current/sql-altertable.html
---

## Why this matters

Code can be rolled back in seconds; a dropped column can't. Database changes are where most risky deployments go wrong: a migration that locks the orders table for 10 minutes, a renamed column that breaks the old version still serving traffic, a rollback that can't undo the schema. Safe migrations are a core continuous-delivery skill.

## Migrations as code

Schema changes are versioned scripts in the repository, applied in order by a tool that records which ran: Alembic (Python), Django migrations, Flyway and Liquibase (JVM and others), Prisma, Rails, golang-migrate.

```python
# alembic/versions/20260314_add_phone_to_customers.py
def upgrade():
    op.add_column("customers", sa.Column("phone", sa.String(32), nullable=True))

def downgrade():
    op.drop_column("customers", "phone")
```

In the pipeline:

- CI runs migrations on a fresh database (and ideally on a copy of production-like data) in integration tests.
- Deploy runs `alembic upgrade head` **once**, as a separate step or job (a Kubernetes Job or pre-deploy hook), not in every app instance at start-up (several instances racing to migrate is a classic outage).
- Back up (or rely on point-in-time recovery) before risky migrations.

## Expand and contract

During a rolling, blue-green or canary deployment, **old and new code run at the same time** against the same database. So every migration must work with both. Split breaking changes into compatible steps ("parallel change"):

Renaming `customers.fullname` to `customers.name`:

| Step | Deploy | Schema | Code |
| --- | --- | --- | --- |
| 1. Expand | Migration | Add `name` (nullable) | Old code still uses `fullname` |
| 2. | App v2 | | Writes **both** columns, reads `fullname` |
| 3. | Backfill job | Copy `fullname` → `name` in batches | |
| 4. | App v3 | | Reads and writes `name` only |
| 5. Contract | Migration (later, after v2 is gone) | Drop `fullname` | |

Each step can be rolled back on its own; nothing breaks while versions overlap. The same pattern works for splitting tables, changing types and moving data between services.

## Avoiding locks and long migrations

On large tables, some operations lock writes or rewrite the whole table:

- Adding a column with a **constant default** is fast in PostgreSQL 11+; adding a `NOT NULL` constraint to existing data requires scanning: add `CHECK (... IS NOT NULL) NOT VALID`, then `VALIDATE CONSTRAINT` (which doesn't block writes).
- Create indexes with `CREATE INDEX CONCURRENTLY` (Alembic: `postgresql_concurrently=True`, outside a transaction).
- Set a **lock timeout** in migrations (`SET lock_timeout = '5s'`) so a migration waiting for a lock fails instead of blocking all queries behind it.
- **Backfill data in batches** (for example 5,000 rows at a time with pauses) in a background job, not in one giant `UPDATE`.
- Linters like `squawk` (PostgreSQL) catch dangerous migration patterns in CI.

## Rollbacks

- Write `downgrade` steps, but don't rely on them for destructive changes (a dropped column's data is gone).
- Prefer **roll forward**: fix with a new migration and deployment.
- Because expand/contract keeps the schema compatible with the previous app version, you can roll back the **code** without touching the schema.

## Common mistakes

- **Renaming or dropping columns in one step** while old code is still running.
- **Running migrations from every app instance** at start-up.
- **Index creation that locks the table** during peak hours.
- **One huge UPDATE** for backfills, causing locks and replication lag.

## Try it

1. You need to make `orders.customer_email` `NOT NULL` on a 50-million-row table. How do you do it without downtime?
2. Why should migrations run as a separate pipeline step rather than at application start?

Possible answers: 1. Make sure the code always writes an email; backfill nulls in batches; add `CHECK (customer_email IS NOT NULL) NOT VALID`; run `VALIDATE CONSTRAINT` (doesn't block writes); then optionally set `NOT NULL` (PostgreSQL 12+ uses the validated check to skip the full scan) and drop the check. 2. So they run exactly once, with clear logs and failure handling before the new code goes live, instead of many instances racing, holding locks or crashing in a loop if a migration fails.

## Summary

- Migrations are versioned code, tested in CI and applied once per deployment by a dedicated step.
- Expand and contract keeps schemas compatible with old and new code during deployments.
- Avoid long locks: concurrent indexes, NOT VALID constraints, lock timeouts, batched backfills, migration linters.
- Prefer rolling forward; keep schema changes reversible by design.

## Key terms

- **Migration:** A versioned change to a database schema or data.
- **Expand and contract (parallel change):** Changing schemas in compatible steps.
- **Backfill:** Filling new columns or tables with existing data.
- **Lock timeout:** Maximum time a statement waits for a lock.
- **Roll forward:** Fixing a problem with a new change instead of reverting.
