---
title: Logical backups
module: 4
position: 1
minutes: 35
objectives:
  - Back up with pg_dump and pg_dumpall
  - Restore selectively with pg_restore
  - Choose backup formats
skills: [database-backup-recovery]
sources:
  - title: "PostgreSQL 16 documentation: SQL dump"
    url: https://www.postgresql.org/docs/16/backup-dump.html
  - title: "PostgreSQL 16 documentation: pg_dump"
    url: https://www.postgresql.org/docs/16/app-pgdump.html
  - title: "PostgreSQL 16 documentation: pg_restore"
    url: https://www.postgresql.org/docs/16/app-pgrestore.html
---

## Why this matters

Sooner or later someone runs `DELETE` without a `WHERE`, a migration drops the wrong column, or you need yesterday's copy of a table to investigate a bug. **Logical backups** (SQL-level exports with `pg_dump`) are the most flexible tool for these cases: you can restore a single table, move data between PostgreSQL versions or servers, and inspect the contents. They complement physical backups (lesson 4.2), which are better for fast full recovery and point-in-time restores.

## Tools and formats

- `pg_dump` exports **one database** consistently (it uses a snapshot, so it doesn't block normal reads and writes).
- `pg_dumpall` exports **all databases**, or with `--globals-only`, just **roles and tablespaces** (which `pg_dump` doesn't include).
- Formats: **plain SQL** (`-Fp`, restore with `psql`), **custom** (`-Fc`, compressed, selective restore with `pg_restore`), **directory** (`-Fd`, allows parallel dump and restore with `-j`), tar.

## Dump, inspect and restore one table

```python
import subprocess, os, time
env = dict(os.environ, PGHOST="/home/pgrun/db", PGPORT="5433", PGUSER="postgres")
run = lambda *a: subprocess.run(a, env=env, capture_output=True, text=True, check=True).stdout
psql = lambda db, sql: run("psql", "-X", "-q", "-t", "-A", "-d", db, "-c", sql)

for db in ("shop", "shop_restore"): psql("postgres", f"DROP DATABASE IF EXISTS {db}")
psql("postgres", "CREATE DATABASE shop")
psql("shop", """CREATE TABLE customers (id int PRIMARY KEY, name text);
               CREATE TABLE orders (id int PRIMARY KEY, customer_id int REFERENCES customers, total numeric);
               INSERT INTO customers SELECT g, 'customer ' || g FROM generate_series(1, 20000) g;
               INSERT INTO orders SELECT g, 1 + g % 20000, g % 900 FROM generate_series(1, 200000) g;""")

t0 = time.perf_counter()
run("pg_dump", "-d", "shop", "-Fc", "-Z", "6", "-f", "/tmp/shop.dump")
print(f"pg_dump -Fc: {os.path.getsize('/tmp/shop.dump') / 1e6:.1f} MB in {time.perf_counter() - t0:.2f} s "
      f"(database size {psql('shop', 'SELECT pg_size_pretty(pg_database_size(current_database()))').strip()})")
listing = [l for l in run("pg_restore", "-l", "/tmp/shop.dump").splitlines() if l and not l.startswith(";")]
print("dump contains:", [" ".join(l.split()[3:-1]) for l in listing])

psql("shop", "DELETE FROM orders WHERE total > 450")                     # the accident
print("orders after the accidental delete:", psql("shop", "SELECT count(*) FROM orders").strip())

psql("postgres", "CREATE DATABASE shop_restore")                           # restore into a separate database first
run("pg_restore", "-d", "shop_restore", "-t", "orders", "/tmp/shop.dump")
print("orders in the restored copy:", psql("shop_restore", "SELECT count(*) FROM orders").strip())
globals_sql = run("pg_dumpall", "--globals-only")
print("pg_dumpall --globals-only:", sum(l.startswith("CREATE ROLE") for l in globals_sql.splitlines()), "CREATE ROLE statements")
for db in ("shop", "shop_restore"): psql("postgres", f"DROP DATABASE {db}")
os.remove("/tmp/shop.dump")
```

```text
pg_dump -Fc: 0.9 MB in 0.10 s (database size 22 MB)
dump contains: ['TABLE public customers', 'TABLE public orders', 'TABLE DATA public customers', 'TABLE DATA public orders', 'CONSTRAINT public customers customers_pkey', 'CONSTRAINT public orders orders_pkey', 'FK CONSTRAINT public orders orders_customer_id_fkey']
orders after the accidental delete: 100322
orders in the restored copy: 200000
pg_dumpall --globals-only: 7 CREATE ROLE statements
```

Restoring into a **separate database** first is safer than restoring over production: you can compare, then copy back only the missing rows (`INSERT ... SELECT` via `dblink`, `postgres_fdw`, or an export/import). Note that `-t orders` restored only the table's definition and data, not the foreign key to `customers`, which doesn't exist in the new database; selective restores need thought about dependencies. And keep the role definitions (`--globals-only`) with your dumps; they contain password hashes, so protect them like the data.

## Logical backups in practice

- Schedule dumps (cron, systemd timers, Kubernetes CronJobs) and copy them off the server to versioned, encrypted storage with retention rules.
- Use `-Fd -j N` for large databases; dumps of hundreds of gigabytes take hours, and restores are often slower (indexes are rebuilt), so measure both.
- A dump is a snapshot at one moment: everything after it is lost unless you also have WAL archiving.
- Restore regularly into a test server and run checks (lesson 4.3).
- Use dumps to **upgrade** across major versions or move between platforms (lesson 5.3).

## Common mistakes

- **Restoring over production** in a hurry.
- **Forgetting roles** (globals) and extensions.
- **Dumps stored on the same server.**
- **Never measuring restore time.**
- **Plain-format dumps for big databases**, losing selective and parallel restore.

## Try it

A developer dropped the `discounts` table at 15:20. The nightly custom-format dump ran at 02:00. What can you recover, and how?

Possible answer: restore the table from the 02:00 dump into a separate database with `pg_restore -d recovery_db -t discounts nightly.dump`, verify it, then copy it back into production (recreating dependent objects and grants). Changes made to `discounts` between 02:00 and 15:20 are lost unless WAL archiving allows point-in-time recovery to 15:19 (lesson 4.2). Afterwards: review why a developer could drop production tables.

## Summary

- `pg_dump` makes consistent logical backups of one database; `pg_dumpall --globals-only` captures roles; custom and directory formats allow selective and parallel restores.
- Restore into a separate database first, then copy back what's needed; watch dependencies in selective restores.
- Store dumps off-server, encrypted, with retention; measure dump and restore times; combine with physical backups for point-in-time recovery.

## Key terms

- **Logical backup:** An export of database contents as SQL or a structured archive.
- **pg_dump / pg_restore:** Tools to export and restore a database.
- **Custom format (-Fc):** Compressed archive supporting selective restore.
- **Directory format (-Fd):** Archive supporting parallel dump and restore.
- **Globals:** Cluster-wide objects such as roles and tablespaces.
