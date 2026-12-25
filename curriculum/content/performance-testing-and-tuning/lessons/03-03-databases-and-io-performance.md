---
title: Databases and I/O performance
module: 3
position: 3
minutes: 40
objectives:
  - Find slow queries and N+1 patterns
  - Use indexes and query plans
  - Reduce I/O round trips
skills: [performance-diagnosis, performance-tuning-capacity]
sources:
  - title: "PostgreSQL documentation: Using EXPLAIN"
    url: https://www.postgresql.org/docs/current/using-explain.html
  - title: "Markus Winand: Use The Index, Luke"
    url: https://use-the-index-luke.com/
  - title: "SQLite: EXPLAIN QUERY PLAN"
    url: https://www.sqlite.org/eqp.html
---

## Why this matters

In most business applications, the slowest part of a request is talking to storage: databases, caches, file systems and other services over the network. A page that runs 300 queries because of an ORM loop, a query scanning ten million rows for lack of an index, or a service calling another service once per item can turn milliseconds into seconds. These problems are common, easy to detect with the right tools, and often fixed with small changes.

## Finding slow queries

- **Database statistics**: PostgreSQL's `pg_stat_statements` (total and mean time per query shape), MySQL's slow query log and Performance Schema.
- **Application tracing**: spans per query show counts and durations per request (OpenTelemetry).
- **ORM logging** in development: print queries and count them per request.
- Prioritise by **total time** (calls × mean), not only the slowest single query.

## N+1 queries and indexes

The classic pattern: load a list (1 query), then load related data for each item (N queries). And the classic fix for slow lookups: an index. Both are visible with SQLite:

```python
import sqlite3, random, time
random.seed(0)
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE customers(id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL, created TEXT);
""")
db.executemany("INSERT INTO customers VALUES (?,?,?)", [(i, f"Customer {i}", random.choice(["Kazan", "Moscow", "Tula"])) for i in range(20000)])
db.executemany("INSERT INTO orders VALUES (?,?,?,?)", [(i, random.randrange(20000), round(random.uniform(5, 500), 2), f"2026-{random.randint(1,12):02d}-15") for i in range(300000)])

def timed(label, f):
    t0 = time.perf_counter(); r = f(); print(f"{label:46} {(time.perf_counter() - t0) * 1e3:8.1f} ms"); return r

recent = db.execute("SELECT id, customer_id FROM orders WHERE created = '2026-12-15' LIMIT 200").fetchall()
def n_plus_one():
    return [db.execute("SELECT name FROM customers WHERE id = ?", (c,)).fetchone()[0] for _, c in recent]
def join():
    return [r[0] for r in db.execute("""SELECT c.name FROM orders o JOIN customers c ON c.id = o.customer_id
                                        WHERE o.created = '2026-12-15' LIMIT 200""")]
a = timed("N+1: 200 separate customer lookups", n_plus_one)
b = timed("one JOIN query", join)
print("same names:", sorted(a) == sorted(b))

q = "SELECT count(*), round(sum(total), 2) FROM orders WHERE customer_id = 4242"
print("\nplan before index:", db.execute("EXPLAIN QUERY PLAN " + q).fetchall()[0][-1])
timed("order total for one customer (no index)", lambda: [db.execute(q).fetchone() for _ in range(20)])
db.execute("CREATE INDEX idx_orders_customer ON orders(customer_id)")
print("plan after index: ", db.execute("EXPLAIN QUERY PLAN " + q).fetchall()[0][-1])
timed("order total for one customer (with index)", lambda: [db.execute(q).fetchone() for _ in range(20)])
```

```text
N+1: 200 separate customer lookups                  0.3 ms
one JOIN query                                      0.2 ms
same names: True

plan before index: SCAN orders
order total for one customer (no index)           151.5 ms
plan after index:  SEARCH orders USING INDEX idx_orders_customer (customer_id=?)
order total for one customer (with index)           0.1 ms
```

In-process SQLite makes each query extremely cheap (microseconds), so the N+1 penalty here is tiny: both versions take well under a millisecond. Over a network to a database server, each round trip adds a millisecond or more, so 200 lookups add 200 ms or more to one page. The index turns a full scan of 300,000 rows into a direct lookup, a dramatic difference that grows with table size.

## Reading query plans

`EXPLAIN` (PostgreSQL: `EXPLAIN (ANALYZE, BUFFERS)`) shows how the database executes a query: sequential versus index scans, join methods (nested loop, hash, merge), sorts, estimated versus actual rows. Warning signs: sequential scans on large tables for selective filters, estimates far from actual rows (stale statistics), sorts spilling to disk, nested loops over large inputs. Indexes cost write time and storage, so add them for real query patterns; composite index column order matters (equality columns first, then ranges). (The SQL and Advanced Database Design courses cover these in depth.)

## Reducing round trips and I/O

- **Batch**: `WHERE id IN (...)`, bulk inserts, ORM eager loading (`select_related`, `joinedload`).
- **Paginate** with keyset pagination (`WHERE id > last_id LIMIT 50`) rather than large `OFFSET`s.
- **Select only needed columns**; avoid `SELECT *` on wide tables.
- **Connection pooling** to avoid connection setup per request (lesson 4.2).
- **Cache** results of expensive, frequently repeated queries (lesson 4.1).
- For service calls: batch APIs, parallel calls where independent, and timeouts.
- For files: sequential large reads, buffering, avoiding `fsync` per small write unless required.

## Common mistakes

- **ORM loops causing N+1 queries.**
- **Missing indexes** on foreign keys and common filters.
- **Too many indexes** slowing writes.
- **Large OFFSET pagination.**
- **Optimising a query in isolation** without checking its share of total time.

## Try it

`pg_stat_statements` shows a query `SELECT * FROM products WHERE id = $1` with 4.2 million calls per hour and 0.3 ms mean time, and a report query with 12 calls per hour and 9 s mean. Which do you look at first?

Possible answer: total time: the product lookup costs 4.2M × 0.3 ms ≈ 21 minutes of database time per hour; the report 12 × 9 s ≈ 1.8 minutes. The lookup is fast individually but probably an N+1 pattern (batch it, cache it, or eager-load); fix that first for overall load, then look at the report (indexes, a materialised view, or running it on a replica) for its users' experience.

## Summary

- Find slow queries with database statistics, tracing and ORM logs, prioritising by total time.
- Eliminate N+1 patterns with joins and batching; add indexes for real query patterns and read query plans.
- Reduce round trips and I/O: batch, paginate with keys, select needed columns, pool connections, cache, and use efficient file access.

## Key terms

- **N+1 query problem:** One query for a list plus one per item.
- **Index:** A data structure that speeds up lookups by key.
- **Query plan:** How the database executes a query.
- **Sequential scan:** Reading a whole table.
- **Keyset pagination:** Paging by the last seen key rather than offsets.
- **Round trip:** A request–response exchange over a connection.
