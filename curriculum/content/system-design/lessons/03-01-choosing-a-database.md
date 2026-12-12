---
title: Choosing a database
module: 3
position: 1
minutes: 30
objectives:
  - Compare relational, document, key-value, wide-column, search, time-series and graph databases
  - Choose a data store from access patterns, consistency and scale needs
  - Combine several stores without losing a single source of truth
skills: [scalable-data-design]
sources:
  - title: "Martin Kleppmann: Designing Data-Intensive Applications, chapter 2"
    url: https://dataintensive.net/
  - title: "PostgreSQL documentation"
    url: https://www.postgresql.org/docs/current/
  - title: "Amazon DynamoDB: Best practices for designing and architecting"
    url: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html
---

## Why this matters

The database is the hardest part of a system to change later: data outlives code. Picking a store because it's fashionable ("we need NoSQL to scale") has hurt many projects; picking one that doesn't match how the data is read and written hurts as well. The right choice comes from access patterns and requirements.

## The main families

| Type | Model | Strengths | Examples |
| --- | --- | --- | --- |
| **Relational** | Tables, SQL, joins, transactions | Flexible queries, strong consistency, constraints; scales further than most think | PostgreSQL, MySQL, SQL Server |
| **Document** | JSON-like documents | Flexible schema, whole-object reads | MongoDB, Couchbase, Firestore |
| **Key-value** | Key → value | Very fast, simple, huge scale | Redis, DynamoDB, etcd |
| **Wide-column** | Partitioned rows with many columns | Massive write throughput across many nodes | Cassandra, ScyllaDB, Bigtable |
| **Search** | Inverted indexes | Full-text, fuzzy and faceted search | Elasticsearch/OpenSearch, Meilisearch |
| **Time-series** | Timestamped measurements | Metrics, IoT, efficient compression and aggregation | TimescaleDB, InfluxDB, Prometheus |
| **Graph** | Nodes and relationships | Deep relationship queries (friends of friends, fraud rings) | Neo4j, Neptune |
| **Analytical (OLAP)** | Columnar storage | Aggregations over billions of rows | ClickHouse, BigQuery, Snowflake |
| **NewSQL / distributed SQL** | SQL across many nodes | SQL and transactions at large scale, multi-region | CockroachDB, YugabyteDB, Spanner |

## How to choose

Ask:

1. **What are the access patterns?** "Get a user's last 20 orders", "search products by text", "sum sales per region per day", "store 50,000 sensor readings per second".
2. **How important are transactions and consistency?** Money, inventory and bookings need ACID transactions.
3. **What are the relationships?** Many joins favour relational; self-contained objects favour documents.
4. **What's the scale?** Data size, read and write rates, growth.
5. **What does the team know and what can you operate?** A managed PostgreSQL your team understands beats an exotic cluster nobody can debug at 3 a.m.

**Default:** start with a relational database (PostgreSQL is a strong choice: JSONB for flexible fields, full-text search, extensions such as PostGIS, TimescaleDB, pgvector). Add specialised stores when a specific access pattern needs them.

## Polyglot persistence

Large systems combine stores, each for what it does best:

```text
PostgreSQL (orders, users, payments: source of truth)
   ├─► Redis (cache, sessions, rate limits)
   ├─► OpenSearch (product search; rebuilt from PostgreSQL)
   ├─► ClickHouse/BigQuery (analytics; loaded by a data pipeline)
   └─► object storage (images, invoices)
```

Rules: **one source of truth** per piece of data; derived stores (search, cache, analytics) are fed from it (change data capture with Debezium, or events) and can be rebuilt. Every extra store adds operations, monitoring, backups and consistency work, so add them only when needed.

## Data modelling for access patterns

- **Relational:** normalise first, add indexes for your queries (`EXPLAIN ANALYZE` them), denormalise selectively for hot reads.
- **Document:** embed data read together (an order with its lines), reference data shared or growing without bound (a user's millions of events).
- **Key-value/wide-column (DynamoDB, Cassandra):** design **tables around queries**: the partition key decides where data lives and what you can query efficiently. Changing access patterns later is hard.

## Common mistakes

- **NoSQL "for scale"** when the data has many relationships and needs transactions.
- **Using the main database for full-text search and analytics** at scale until it chokes.
- **Several sources of truth** for the same data, drifting apart.
- **Ignoring operational skills**: backups, upgrades and monitoring for every store.

## Try it

1. Choose stores for a ride-hailing app: users and payments, live driver locations updated every 3 seconds, trip history, and searching places by name.
2. Why is "we'll use MongoDB so we can scale" a weak argument?

Possible answers: 1. PostgreSQL for users, trips and payments (transactions); Redis with geospatial indexes for live driver locations (fast, ephemeral, high write rate); trip history in PostgreSQL (partitioned by time) and copied to an analytics store; a search engine (or PostgreSQL full-text/PostGIS) for places. 2. Scale needs come from numbers you haven't estimated; relational databases handle very large workloads with replicas and partitioning; the choice should follow access patterns, consistency needs and team skills, and a document model can make relational queries and transactions harder.

## Summary

- Database families suit different access patterns: relational, document, key-value, wide-column, search, time-series, graph, analytical, distributed SQL.
- Choose by access patterns, transactions and consistency, relationships, scale and operational skill; default to a relational database.
- Combine stores with one source of truth and rebuildable derived stores.
- Model data around how it's read.

## Key terms

- **Access pattern:** How the application reads and writes data.
- **ACID:** Atomicity, consistency, isolation, durability of transactions.
- **Polyglot persistence:** Using several kinds of data stores in one system.
- **Change data capture (CDC):** Streaming database changes to other systems.
- **Partition key:** The value deciding where a record is stored in a distributed database.
- **OLAP:** Analytical processing over large datasets.
