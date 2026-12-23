---
title: Connection pooling and caching
module: 5
position: 3
minutes: 30
objectives:
  - Explain why connections are expensive
  - Use PgBouncer and application pools
  - Cache safely
skills: [database-concurrency-scaling]
sources:
  - title: "PgBouncer documentation"
    url: https://www.pgbouncer.org/config.html
  - title: "PostgreSQL wiki: number of database connections"
    url: https://wiki.postgresql.org/wiki/Number_Of_Database_Connections
---

## Why this matters

A common outage: traffic grows, the application scales from 4 to 40 instances, each opens 20 connections, and PostgreSQL hits `max_connections` or slows to a crawl under 800 mostly idle connections. Pooling and caching let a modest database serve far more traffic.

## Why connections are expensive

Each PostgreSQL connection is a separate **process** using memory (a few MB, more with large `work_mem` sorts), and opening one takes time (TLS handshake, authentication, process start). Hundreds of active connections compete for CPU and locks; throughput often **falls** past a point. A rough starting point for the number of **actively working** connections is a small multiple of CPU cores, not hundreds.

## Pooling

- **Application-side pools** (HikariCP, SQLAlchemy pool, `pgxpool`, Prisma) keep a fixed set of connections per instance and reuse them.
- **External poolers** (**PgBouncer**, Pgpool-II, Odyssey, cloud proxies such as RDS Proxy) sit between many clients and the database, multiplexing many client connections onto a few server connections.

PgBouncer modes:

| Mode | A server connection is held for | Notes |
|---|---|---|
| Session | The whole client session | Compatible with everything, little multiplexing |
| **Transaction** | One transaction | The usual choice; session state (SET, advisory locks, some prepared statements, LISTEN) doesn't carry over |
| Statement | One statement | Rarely used; no multi-statement transactions |

Pool size can be estimated with **Little's law**: connections needed ≈ queries per second × average query time (in seconds), plus headroom:

```python
for qps, avg_ms in [(500, 4), (2000, 8), (2000, 40)]:
    busy = qps * avg_ms / 1000
    print(f"{qps:5} queries/s × {avg_ms:2} ms = {busy:4.0f} connections busy on average -> pool of about {max(4, round(busy * 1.5))}")
instances, per_instance = 40, 20
print(f"\nwithout a shared pooler: {instances} app instances × {per_instance} = {instances * per_instance} connections to the database")
```

```text
  500 queries/s ×  4 ms =    2 connections busy on average -> pool of about 4
 2000 queries/s ×  8 ms =   16 connections busy on average -> pool of about 24
 2000 queries/s × 40 ms =   80 connections busy on average -> pool of about 120

without a shared pooler: 40 app instances × 20 = 800 connections to the database
```

Even 2 000 queries a second need only about 16 busy connections if queries take 8 ms. If they take 40 ms, the fix is usually **faster queries**, not more connections. A shared pooler (or small per-instance pools sized from this calculation) keeps the database at a healthy connection count however many app instances run.

## Caching

The fastest query is the one you don't run:

- **Application cache** (Redis, Memcached, in-process caches) for expensive, frequently read, rarely changing data: product catalogues, permissions, rendered pages, configuration.
- **HTTP caching and CDNs** for public responses.
- **Materialised views** or summary tables for heavy aggregates (lesson 1.2).

Caching rules:

- Decide the **invalidation** strategy: time-to-live (TTL), delete on write, or versioned keys. "There are only two hard things in computer science: cache invalidation and naming things."
- Prevent **cache stampedes** (many requests recomputing the same expired key): locking, early refresh or request coalescing.
- Never cache data where **staleness is unsafe** (balances, stock at checkout) without care.
- Monitor hit rates; a cache with a 20% hit rate adds complexity for little gain.

PostgreSQL itself caches pages in `shared_buffers` and relies on the OS page cache; a high cache hit ratio (`blks_hit` vs `blks_read` in `pg_stat_database`) shows the working set fits in memory.

## Common mistakes

- **Huge `max_connections`** instead of pooling.
- **Pool sizes multiplied by autoscaling** with no shared pooler.
- **Session features used through transaction pooling** (SET, advisory locks, LISTEN).
- **Caches without invalidation**, serving stale data for hours.
- **Caching to hide slow queries** that should be fixed.

## Try it

Your API handles 1 200 requests per second; each runs 3 queries averaging 5 ms. You run 10 instances with pools of 50. What's wrong, and what pool size would you use?

Possible answer: 1 200 × 3 × 0.005 = 18 connections busy on average, but 10 × 50 = 500 connections are allowed, so bursts can overload the database. Put PgBouncer in transaction mode in front with a server pool of about 25–30, or set per-instance pools of about 3–5, and add caching for the most repeated reads.

## Summary

- Connections are processes; too many active ones reduce throughput, so pool them.
- Use application pools and a shared pooler such as PgBouncer in transaction mode, sized with Little's law.
- Cache expensive, frequently read data with clear invalidation and stampede protection; don't cache to hide slow queries.

## Key terms

- **Connection pool:** A reusable set of open database connections.
- **PgBouncer:** A lightweight PostgreSQL connection pooler.
- **Transaction pooling:** Assigning a server connection per transaction.
- **Little's law:** Concurrency = throughput × latency.
- **Cache invalidation:** Removing or refreshing stale cached data.
- **Cache stampede:** Many clients recomputing the same expired value at once.
