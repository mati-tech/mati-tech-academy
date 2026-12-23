---
title: Data architecture choices
module: 2
position: 3
minutes: 35
objectives:
  - Choose relational, document, key-value and analytical stores
  - Plan data ownership and consistency
  - Handle reporting and analytics needs
skills: [solution-requirements-design, solution-quality-tradeoffs]
sources:
  - title: "Kleppmann: Designing Data-Intensive Applications (O'Reilly)"
    url: https://dataintensive.net/
  - title: "PostgreSQL documentation"
    url: https://www.postgresql.org/docs/
  - title: "Martin Fowler: Polyglot persistence"
    url: https://martinfowler.com/bliki/PolyglotPersistence.html
---

## Why this matters

Data outlives applications. The choice of data stores, who owns which data, how consistent it must be, and how analytics gets its data determine performance, integrity and cost for years. Migrating data later is one of the hardest and riskiest changes there is.

## Kinds of data stores

| Store | Examples | Best for | Less suited for |
|---|---|---|---|
| **Relational (SQL)** | PostgreSQL, MySQL, SQL Server, Oracle | Structured data with relationships, transactions, ad-hoc queries; the right default for most business systems | Massive write scale-out without care; highly variable schemas |
| **Document** | MongoDB, Couchbase, PostgreSQL JSONB | Aggregates read and written together (a product with variable attributes, a user profile) | Many cross-document relationships and transactions |
| **Key-value / cache** | Redis/Valkey, Memcached, DynamoDB | Sessions, caching, counters, very fast lookups by key | Complex queries |
| **Wide-column** | Cassandra, ScyllaDB, HBase | Huge write volumes, time-series, known access patterns | Ad-hoc queries, joins |
| **Search** | Elasticsearch/OpenSearch | Full-text search, faceted navigation, log search | System of record |
| **Analytical (columnar)** | ClickHouse, BigQuery, Snowflake, Greenplum | Aggregations over billions of rows, BI | Many small transactional updates |
| **Object storage** | S3-compatible storage | Files, images, backups, data lakes | Low-latency small updates |
| **Graph** | Neo4j | Deep relationship traversal (fraud networks, recommendations) | General-purpose workloads |

Use the **fewest stores that meet the needs**: each new technology adds operations, skills and failure modes. A relational database with a cache and object storage covers a large share of business solutions.

## Ownership and consistency

- Every piece of data should have **one system of record** (the customer master in the CRM, prices in the ERP); other systems hold copies that they don't edit.
- Decide where **strong consistency** is required (account balances, stock reservation) and where **eventual consistency** is fine (search index, recommendations, reporting).
- Across services, avoid distributed transactions; use **sagas** (sequences of local transactions with compensating actions, like releasing a stock reservation if payment fails).
- Plan for **reference data and master data management** when several systems share customers or products.

## Sizing a store

A quick estimate prevents surprises:

```python
orders_per_day = 40_000
lines_per_order = 3.5
bytes_per_order = 1_200          # row incl. indexes, rough
bytes_per_line = 400
years = 5
growth = 0.30                   # 30% more orders each year

total_bytes, daily = 0, orders_per_day
for year in range(1, years + 1):
    year_bytes = daily * 365 * (bytes_per_order + lines_per_order * bytes_per_line)
    total_bytes += year_bytes
    print(f"year {year}: {daily:7.0f} orders/day, {year_bytes / 1e9:6.1f} GB added, total {total_bytes / 1e9:6.1f} GB")
    daily *= 1 + growth
peak_writes = orders_per_day * (1 + growth) ** (years - 1) * (1 + lines_per_order) / (8 * 3600) * 3   # busy 8 h, 3x peak factor
print(f"peak write rate in year {years}: ~{peak_writes:.0f} rows/second")
```

```text
year 1:   40000 orders/day,   38.0 GB added, total   38.0 GB
year 2:   52000 orders/day,   49.3 GB added, total   87.3 GB
year 3:   67600 orders/day,   64.2 GB added, total  151.5 GB
year 4:   87880 orders/day,   83.4 GB added, total  234.9 GB
year 5:  114244 orders/day,  108.4 GB added, total  343.3 GB
peak write rate in year 5: ~54 rows/second
```

Hundreds of gigabytes and tens of writes per second are comfortable for a single well-run PostgreSQL instance with replicas; there's no need for a distributed database here. Doing the arithmetic often removes the temptation to over-engineer, and sometimes reveals a real scaling problem early.

## Reporting and analytics

Running heavy reports on the transactional database slows the business. Options in increasing scale: **read replicas** for operational reports; a **reporting schema** fed by CDC; a **data warehouse** or lakehouse (ClickHouse, Greenplum, cloud warehouses) with ELT pipelines and BI tools for cross-system analytics. Keep personal data handling (lesson 4.1 of security, 152-FZ localisation) in mind for every copy.

## Common mistakes

- **New database technology per service** without need.
- **No system of record**, so data is edited in several places and diverges.
- **Distributed transactions across services.**
- **Analytics on the production database.**
- **Ignoring data retention and deletion** requirements.

## Try it

A marketplace needs product catalogue search with filters, order processing with payments, and seller sales dashboards. Choose data stores and justify them.

Possible answer: PostgreSQL as the system of record for sellers, products and orders (transactions, relationships); OpenSearch for catalogue search and facets, fed asynchronously from product changes (eventual consistency acceptable, search isn't the source of truth); Redis for sessions and caching hot product pages; object storage for product images; ClickHouse (or a warehouse) fed by CDC from orders for seller dashboards and analytics, keeping heavy queries off PostgreSQL. Payments: the payment provider holds card data; the order database stores tokens and payment status.

## Summary

- Match stores to data and access patterns (relational by default; document, key-value, wide-column, search, analytical, object, graph where justified) and use as few as possible.
- Give each data item one system of record, decide where strong vs eventual consistency is needed, and use sagas instead of distributed transactions.
- Estimate size and load early, and separate analytics from transactional workloads.

## Key terms

- **System of record:** The authoritative source for a data item.
- **Strong / eventual consistency:** Reads always see the latest write / eventually see it.
- **Saga:** A sequence of local transactions with compensating actions.
- **Read replica:** A copy of a database for read queries.
- **Data warehouse:** A store optimised for analytical queries.
- **Polyglot persistence:** Using different data stores for different needs.
