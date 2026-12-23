---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Diagnose and fix a slow system end to end
  - Show the course outcomes in a final quiz
skills: [database-schema-design, query-performance-tuning, database-concurrency-scaling]
sources:
  - title: "PostgreSQL documentation"
    url: https://www.postgresql.org/docs/current/
  - title: "Use The Index, Luke"
    url: https://use-the-index-luke.com/
---

## You've reached the end

You can now design and tune PostgreSQL databases: normalise deliberately and enforce integrity with constraints; understand B-trees and design composite, covering, partial, expression and specialised indexes; read query plans and fix misestimates; understand join strategies, window functions and CTEs; avoid N+1 queries, OFFSET pagination and non-sargable conditions; choose isolation levels, handle locks and deadlocks; keep MVCC healthy with vacuum; scale with partitioning, replication, pooling and caching; monitor with pg_stat_statements; and choose the right data store. The final quiz checks the ideas; the capstone asks you to take a slow application and make it fast and correct.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Design | Explain pages and scans; normalise to 3NF/BCNF; use constraints and the right types |
| 2. Indexing | Explain B-trees; design composite, covering, partial and GIN/BRIN indexes; read plans |
| 3. Queries | Explain join algorithms; use window functions and CTEs; fix N+1 and pagination |
| 4. Concurrency | Choose isolation levels; avoid lost updates and deadlocks; keep vacuum healthy |
| 5. Scaling | Partition by time; use replicas with lag in mind; pool connections and cache |
| 6. Operations | Rank queries by total time; tune settings; choose data stores |

## Diagnose a slow system

Before the quiz, work through this: an online shop's product pages slow from 80 ms to 2 seconds as the catalogue grows; the database CPU is at 90% and there are 600 connections.

1. **Connections**: 600 connections suggest no pooling; add PgBouncer in transaction mode with a small server pool.
2. **Top queries**: pg_stat_statements shows a review-average query with 2 million calls a day at 40 ms each (a sequential scan): add an index on `reviews (product_id)` or keep a precomputed rating on the product.
3. **Application**: the page runs 30 queries (an N+1 for related products); replace with one join.
4. **Pagination**: category pages use OFFSET; switch to keyset pagination.
5. **Vacuum**: the `product_views` counter table has 40 million dead tuples because a long-running report holds an old snapshot; fix the report's transaction and tune autovacuum, or move counters to Redis.
6. **Measure** after each change, and add slow-query logging and dashboards to catch the next regression.

## Where to go next

- **Courses here:** System Design, Data Engineering (when published), Monitoring and Observability, Cloud Architecture and Design.
- **Reading:** the PostgreSQL documentation (performance and internals chapters), *SQL Performance Explained* (Winand), *Designing Data-Intensive Applications* (Kleppmann), *PostgreSQL 14 Internals* (Rogov, free from Postgres Professional).
- **Practice:** load a large open dataset, record pg_stat_statements for a realistic workload, and optimise it; contribute to an open-source project's database layer.

## Key terms

- **Index:** A structure for finding rows without scanning the table.
- **Query plan:** The steps the database uses to execute a query.
- **Isolation level:** The visibility rules between concurrent transactions.
- **MVCC:** Multiversion concurrency control.
- **Connection pooler:** A component that shares database connections among many clients.
