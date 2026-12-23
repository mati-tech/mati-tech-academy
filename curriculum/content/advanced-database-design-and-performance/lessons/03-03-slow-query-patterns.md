---
title: Slow query patterns
module: 3
position: 3
minutes: 30
objectives:
  - Avoid N+1 queries
  - Paginate efficiently with keyset pagination
  - Avoid non-sargable conditions
skills: [query-performance-tuning]
sources:
  - title: "Use The Index, Luke: paging through results"
    url: https://use-the-index-luke.com/no-offset
  - title: "Use The Index, Luke: functions in WHERE clauses"
    url: https://use-the-index-luke.com/sql/where-clause/functions
---

## Why this matters

A handful of patterns cause most slow-database incidents in applications. They often look fine in development with small data and only hurt in production. Recognising them in code review saves days of firefighting later.

## N+1 queries

The application runs one query for a list, then **one more query per item**:

```text
orders = db.query("SELECT * FROM orders WHERE customer_id = $1", cid)        # 1 query
for o in orders:
    o.items = db.query("SELECT * FROM order_items WHERE order_id = $1", o.id)  # N more queries
```

Each query is fast, but 200 orders means 201 round trips; with 1 ms network latency each, that's 0.2 seconds of pure waiting, and much more under load. Fixes: a **join**, one query with `WHERE order_id = ANY($1)` for all IDs, or the ORM's eager loading (`select_related`/`prefetch_related` in Django, `joinedload`/`selectinload` in SQLAlchemy, `include` in Prisma). Watch query counts per request in logs or APM tools.

## Pagination: OFFSET versus keyset

`OFFSET 100000 LIMIT 20` makes the database read and throw away 100 000 rows on every page: deep pages get slower and slower. **Keyset** (seek) pagination remembers the last row's sort key and asks for rows after it, which an index answers directly:

```sql
DO $$ BEGIN PERFORM setseed(0.5); END $$;
CREATE TABLE posts (id bigint PRIMARY KEY, published_at timestamptz NOT NULL, title text NOT NULL);
INSERT INTO posts SELECT g, timestamptz '2020-01-01' + g * interval '1 minute', 'post ' || g FROM generate_series(1, 2000000) g;
CREATE INDEX posts_published_idx ON posts (published_at DESC, id DESC);
VACUUM ANALYZE posts;

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT id, title FROM posts ORDER BY published_at DESC, id DESC OFFSET 1000000 LIMIT 20;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT id, title FROM posts
WHERE (published_at, id) < (timestamptz '2021-11-25 10:41:00+03', 1000001)   -- last row of the previous page
ORDER BY published_at DESC, id DESC LIMIT 20;
```

```text
                                    QUERY PLAN                                     
-----------------------------------------------------------------------------------
 Limit (actual rows=20 loops=1)
   ->  Index Scan using posts_published_idx on posts (actual rows=1000020 loops=1)
 Planning Time: 0.132 ms
 Execution Time: 88.440 ms
(4 rows)

                                                   QUERY PLAN                                                   
----------------------------------------------------------------------------------------------------------------
 Limit (actual rows=20 loops=1)
   ->  Index Scan using posts_published_idx on posts (actual rows=20 loops=1)
         Index Cond: (ROW(published_at, id) < ROW('2021-11-25 10:41:00+03'::timestamp with time zone, 1000001))
 Planning Time: 0.120 ms
 Execution Time: 0.052 ms
(5 rows)
```

The OFFSET query reads a million index entries to skip them; the keyset query jumps directly to the right place, so every page is as fast as the first. Use a unique tie-breaker (`id`) in the sort and the comparison. The trade-off: keyset pagination supports "next" and "previous", not "jump to page 5 000".

## Non-sargable conditions

A condition is **sargable** if it can use an index ("search argument able"). Wrapping the column in a function or arithmetic hides it:

| Slow | Fast |
|---|---|
| `WHERE date(created_at) = '2026-12-01'` | `WHERE created_at >= '2026-12-01' AND created_at < '2026-12-02'` |
| `WHERE lower(email) = $1` | Expression index on `lower(email)`, or store normalised emails |
| `WHERE price * 1.2 > 1000` | `WHERE price > 1000 / 1.2` |
| `WHERE customer_id::text = $1` | Pass the right type: `WHERE customer_id = $1::int` |
| `WHERE name LIKE '%anna%'` | Trigram GIN index or full-text search |
| `WHERE a = 1 OR b = 2` (sometimes) | Separate indexes (bitmap OR) or `UNION ALL` |

## Other common culprits

- **`SELECT *`** pulling large columns (JSON, text) nobody uses, and blocking index-only scans.
- **`COUNT(*)` on huge tables for every page view**: cache it or use an estimate (`reltuples` from `pg_class`).
- **Missing `LIMIT`** on queries that only need a few rows.
- **Long transactions** that hold locks and block vacuum (module 4).
- **Unbounded `IN` lists** of thousands of literals: use `= ANY($1::bigint[])` or a temporary table.
- **Triggers and cascades** doing hidden work on every write.

## Common mistakes

- **Trusting the ORM** without looking at the SQL it generates.
- **OFFSET pagination** on large, frequently browsed tables.
- **Functions on indexed columns** in WHERE.
- **Implicit type casts** in joins and filters.
- **Testing only the first page** of a list.

## Try it

An API endpoint lists a user's 50 latest notifications, each with the sender's name, and takes 600 ms. Logs show 51 queries per request. What's the problem and the fix?

Possible answer: an N+1 pattern: one query for notifications, then one per notification to load the sender. Fix with a single join (`SELECT n.*, u.name FROM notifications n JOIN users u ON u.id = n.sender_id WHERE n.user_id = $1 ORDER BY n.created_at DESC LIMIT 50`) or the ORM's eager loading, and make sure there's an index on `notifications (user_id, created_at DESC)`.

## Summary

- N+1 queries multiply round trips; fix with joins, batched `ANY` queries or eager loading.
- Keyset pagination keeps deep pages fast; OFFSET reads and discards every skipped row.
- Keep conditions sargable, avoid SELECT *, unbounded counts and implicit casts, and review the SQL your ORM produces.

## Key terms

- **N+1 problem:** One query for a list plus one per item.
- **Keyset pagination:** Paging by "rows after the last seen key".
- **Sargable:** A condition that can use an index.
- **Eager loading:** Loading related data in advance with fewer queries.
- **Round trip:** A request and response between application and database.
