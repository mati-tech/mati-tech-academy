---
title: Monitoring and tuning
module: 6
position: 1
minutes: 30
objectives:
  - Use pg_stat_statements to find costly queries
  - Tune key configuration settings
  - Build a performance tuning routine
skills: [query-performance-tuning]
sources:
  - title: "PostgreSQL: pg_stat_statements"
    url: https://www.postgresql.org/docs/current/pgstatstatements.html
  - title: "PostgreSQL wiki: Tuning your PostgreSQL server"
    url: https://wiki.postgresql.org/wiki/Tuning_Your_PostgreSQL_Server
  - title: "PostgreSQL: monitoring statistics views"
    url: https://www.postgresql.org/docs/current/monitoring-stats.html
---

## Why this matters

You can't tune what you can't see. In a real system the slowest single query is often not the problem: a 2 ms query run 50 000 times a minute costs more than a 3-second report run once an hour. Systematic monitoring shows where the database actually spends its time, so effort goes where it pays off.

## pg_stat_statements

The `pg_stat_statements` extension (loaded through `shared_preload_libraries`) aggregates statistics for every normalised query: calls, total and mean time, rows, cache hits and reads. Sorting by **total time** finds the queries that cost the most overall.

```sql
CREATE EXTENSION pg_stat_statements;
DO $$ BEGIN PERFORM setseed(0.7); END $$;
CREATE TABLE products (id int PRIMARY KEY, category text NOT NULL, price numeric(10,2) NOT NULL);
INSERT INTO products SELECT g, 'cat' || (g % 200), round((random() * 10000)::numeric, 2) FROM generate_series(1, 200000) g;
CREATE TABLE reviews (id bigint PRIMARY KEY, product_id int NOT NULL, rating int NOT NULL);
INSERT INTO reviews SELECT g, 1 + (random() * 199999)::int, 1 + (random() * 4)::int FROM generate_series(1, 1000000) g;
ANALYZE;
SET pg_stat_statements.track = 'all';    -- also count statements run inside functions and DO blocks
SELECT pg_stat_statements_reset();

-- simulate a workload: a frequent product page query (missing index on reviews.product_id) and a rare report
DO $$
BEGIN
  FOR i IN 1..300 LOOP
    PERFORM avg(rating) FROM reviews WHERE product_id = 1 + (i * 37) % 200000;
    PERFORM price FROM products WHERE id = 1 + (i * 37) % 200000;
  END LOOP;
  PERFORM category, avg(price) FROM products GROUP BY category;
END $$;

SELECT calls, round(total_exec_time::numeric, 1) AS total_ms, round(mean_exec_time::numeric, 2) AS mean_ms,
       left(regexp_replace(query, '\s+', ' ', 'g'), 70) AS query
FROM pg_stat_statements WHERE query NOT ILIKE '%pg_stat_statements%' AND query NOT LIKE 'DO %' AND query NOT LIKE 'SET %'
ORDER BY total_exec_time DESC LIMIT 3;
```

```text
 pg_stat_statements_reset 
--------------------------
 
(1 row)

 calls | total_ms | mean_ms |                                 query                                 
-------+----------+---------+-----------------------------------------------------------------------
   300 |   7385.4 |   24.62 | SELECT avg(rating) FROM reviews WHERE product_id = $3 + (i * $4) % $5
     1 |     25.8 |   25.81 | SELECT category, avg(price) FROM products GROUP BY category
   300 |      5.8 |    0.02 | SELECT price FROM products WHERE id = $3 + (i * $4) % $5
(3 rows)
```

The product page's review query dominates total time because it runs often and scans the reviews table each time. One index fixes it:

```sql
CREATE INDEX reviews_product_idx ON reviews (product_id);
SET pg_stat_statements.track = 'all';
SELECT pg_stat_statements_reset();
DO $$
BEGIN
  FOR i IN 1..300 LOOP
    PERFORM avg(rating) FROM reviews WHERE product_id = 1 + (i * 37) % 200000;
  END LOOP;
END $$;
SELECT calls, round(total_exec_time::numeric, 1) AS total_ms, round(mean_exec_time::numeric, 3) AS mean_ms,
       left(regexp_replace(query, '\s+', ' ', 'g'), 70) AS query
FROM pg_stat_statements WHERE query LIKE '%reviews%' AND query NOT LIKE 'DO %' AND query NOT LIKE 'CREATE%';
```

```text
 pg_stat_statements_reset 
--------------------------
 
(1 row)

 calls | total_ms | mean_ms |                                 query                                 
-------+----------+---------+-----------------------------------------------------------------------
   300 |      3.0 |   0.010 | SELECT avg(rating) FROM reviews WHERE product_id = $3 + (i * $4) % $5
(1 row)
```

## Other views worth watching

| View | Shows |
|---|---|
| `pg_stat_activity` | Current sessions, states, waits, long-running queries |
| `pg_stat_user_tables` | Seq vs index scans per table, dead tuples, vacuum times |
| `pg_stat_user_indexes` | How often each index is used (find unused ones) |
| `pg_stat_database` | Cache hit ratio, deadlocks, temp files |
| `pg_locks` | Who holds and waits for locks |

Also enable `log_min_duration_statement` (for example 500 ms) to log slow queries, and `auto_explain` to log their plans. Graph metrics over time with tools such as Prometheus with postgres_exporter and Grafana, or pganalyze, Percona PMM, or a managed provider's dashboards.

## Key configuration settings

| Setting | Typical starting point |
|---|---|
| `shared_buffers` | About 25% of RAM |
| `effective_cache_size` | 50–75% of RAM (a hint for the planner) |
| `work_mem` | Per sort or hash operation: 16–64 MB, more for analytics sessions (beware: × many operations × connections) |
| `maintenance_work_mem` | 256 MB–2 GB for vacuum and index builds |
| `random_page_cost` | 1.1 on SSDs |
| `max_connections` | Modest (100–300) with a pooler |
| `checkpoint_timeout`, `max_wal_size` | Larger values smooth write bursts |
| Autovacuum settings | Tuned for big tables (lesson 4.3) |

Tools such as PGTune give starting values. Change one thing at a time and measure.

## A tuning routine

1. Check **health**: errors, connection counts, replication lag, disk space, vacuum and wraparound.
2. Find the **top queries by total time** in pg_stat_statements.
3. **EXPLAIN ANALYZE** them; fix with indexes, rewrites or statistics.
4. Look for **application patterns**: N+1, missing pooling, missing caching.
5. Revisit **configuration** and hardware only after that.
6. Record the before and after numbers.

## Common mistakes

- **Tuning configuration first** when queries are the problem.
- **Focusing on the slowest single query** rather than total time.
- **Huge `work_mem`** globally, causing out-of-memory under load.
- **No slow-query logging** in production.
- **Never resetting or reviewing** statistics after changes.

## Try it

pg_stat_statements shows query A: 120 calls, mean 2 500 ms; query B: 900 000 calls, mean 3 ms. Which do you optimise first, and how?

Possible answer: B: 900 000 × 3 ms = 2 700 seconds of total time versus 300 seconds for A. Look at B's plan: shaving it to 0.5 ms (an index, an index-only scan, or caching its result) saves far more than speeding up A. Also check whether the application really needs to call B so often (N+1?).

## Summary

- pg_stat_statements ranks normalised queries by total time; fix the ones that cost most overall.
- Watch activity, table, index and database statistics, log slow queries and graph metrics over time.
- Tune queries and application patterns before configuration; start with sensible settings and change one thing at a time.

## Key terms

- **pg_stat_statements:** An extension that aggregates query statistics.
- **Total execution time:** Calls × mean time; the true cost of a query.
- **auto_explain:** Logs plans of slow queries.
- **shared_buffers:** PostgreSQL's own page cache.
- **work_mem:** Memory per sort or hash operation.
