---
title: Choosing data stores
module: 6
position: 2
minutes: 30
objectives:
  - Use JSONB appropriately
  - Compare relational, document, key-value, columnar and search stores
  - Choose a store for a workload
skills: [database-schema-design]
sources:
  - title: "PostgreSQL: JSON types"
    url: https://www.postgresql.org/docs/current/datatype-json.html
  - title: "PostgreSQL: full text search"
    url: https://www.postgresql.org/docs/current/textsearch.html
  - title: "ClickHouse documentation: what is a columnar database"
    url: https://clickhouse.com/docs/en/intro
---

## Why this matters

"Should we use MongoDB?", "Do we need Elasticsearch?", "Can PostgreSQL handle analytics?" Choosing a data store shapes a system for years. Many teams add new databases they don't need; others force a relational database to do work another store does far better. Understanding the trade-offs, and how far PostgreSQL itself can go, leads to simpler, more reliable systems.

## Semi-structured data in PostgreSQL: JSONB

`jsonb` stores JSON in a binary, indexable form. It's ideal for attributes that vary by item (product specifications, event payloads, settings) alongside normal columns:

```sql
CREATE TABLE products (id int PRIMARY KEY, name text NOT NULL, category text NOT NULL, price numeric(10,2) NOT NULL, attrs jsonb NOT NULL DEFAULT '{}');
INSERT INTO products VALUES
 (1, 'Laptop Pro 14', 'laptop', 129990, '{"ram_gb": 16, "cpu": "M3", "ports": ["usb-c", "hdmi"]}'),
 (2, 'Laptop Air 13', 'laptop', 89990, '{"ram_gb": 8, "cpu": "M2", "ports": ["usb-c"]}'),
 (3, 'Monitor 27', 'monitor', 34990, '{"size_in": 27, "panel": "IPS", "ports": ["hdmi", "dp"]}'),
 (4, 'Monitor 32 4K', 'monitor', 52990, '{"size_in": 32, "panel": "VA", "hdr": true, "ports": ["hdmi", "dp", "usb-c"]}');
INSERT INTO products SELECT g, 'item ' || g, 'misc', 100, jsonb_build_object('n', g) FROM generate_series(5, 100000) g;
CREATE INDEX products_attrs_gin ON products USING gin (attrs jsonb_path_ops);
ANALYZE products;

SELECT name, attrs->>'cpu' AS cpu, (attrs->>'ram_gb')::int AS ram FROM products WHERE attrs @> '{"ram_gb": 16}';
SELECT name, price FROM products WHERE attrs @> '{"ports": ["usb-c", "hdmi"]}' ORDER BY price;
EXPLAIN (COSTS OFF) SELECT name FROM products WHERE attrs @> '{"ports": ["dp"]}';
```

```text
     name      | cpu | ram 
---------------+-----+-----
 Laptop Pro 14 | M3  |  16
(1 row)

     name      |   price   
---------------+-----------
 Monitor 32 4K |  52990.00
 Laptop Pro 14 | 129990.00
(2 rows)

                        QUERY PLAN                         
-----------------------------------------------------------
 Bitmap Heap Scan on products
   Recheck Cond: (attrs @> '{"ports": ["dp"]}'::jsonb)
   ->  Bitmap Index Scan on products_attrs_gin
         Index Cond: (attrs @> '{"ports": ["dp"]}'::jsonb)
(4 rows)
```

The GIN index answers containment (`@>`) queries on any key. Good practice: keep **core, frequently filtered, typed fields as real columns** (price, category, foreign keys) with constraints, and use JSONB for the flexible remainder. If every query digs into JSON, the schema probably needs real columns.

PostgreSQL also offers **full-text search** (`tsvector`, `tsquery`, GIN indexes, Russian and English dictionaries), **trigram** fuzzy matching (`pg_trgm`), **geospatial** data (PostGIS), **vectors** for embeddings (pgvector) and **time-series** extensions (TimescaleDB). For many products, one PostgreSQL covers needs that would otherwise take three systems.

## The landscape

| Store type | Examples | Strengths | Trade-offs |
|---|---|---|---|
| **Relational (OLTP)** | PostgreSQL, MySQL, SQL Server | Transactions, constraints, joins, flexible queries | Scaling writes beyond one primary needs work |
| **Document** | MongoDB, Couchbase | Flexible schema, nested documents, easy horizontal scaling | Weaker joins and multi-document constraints |
| **Key-value / cache** | Redis, Valkey, DynamoDB | Very fast lookups by key, simple scaling | Limited querying |
| **Wide-column** | Cassandra, ScyllaDB | Massive write throughput, multi-region | Queries must be designed around partition keys |
| **Columnar / analytical (OLAP)** | ClickHouse, BigQuery, Snowflake, DuckDB | Fast aggregates over billions of rows | Not for frequent single-row updates |
| **Search** | Elasticsearch, OpenSearch, Meilisearch | Relevance ranking, fuzzy text search, facets | Eventually consistent copies, extra operations |
| **Graph** | Neo4j | Deep relationship traversal | Niche; recursive CTEs often suffice |
| **Distributed SQL** | CockroachDB, YugabyteDB, YDB | SQL with horizontal scaling | Higher latency, operational complexity |

## Choosing

Ask:

1. **Access patterns**: single-row lookups and updates (OLTP)? Large scans and aggregates (OLAP)? Text relevance? Graph traversal?
2. **Consistency needs**: money and inventory need transactions; analytics and search can tolerate delay.
3. **Scale**: data size, write rate, geographic distribution. Most applications fit on one well-tuned PostgreSQL primary with replicas for years.
4. **Team and operations**: every extra database is another system to secure, back up, monitor and keep in sync.

A common, healthy architecture: **PostgreSQL as the system of record**, Redis for caching and queues, a columnar store for analytics fed by CDC or ETL, and a search engine only when PostgreSQL full-text search isn't enough.

## Common mistakes

- **Choosing a NoSQL database for "flexibility"** and then rebuilding joins and constraints in code.
- **Running heavy analytics on the OLTP primary.**
- **Everything in JSONB**, losing types and constraints.
- **Several databases with no plan for keeping them consistent.**
- **Distributed databases for small datasets.**

## Try it

An online marketplace needs: orders and payments, product search with typo tolerance, a dashboard of sales by hour over three years, and session storage. Propose a set of data stores.

Possible answer: PostgreSQL for orders, payments, products and users (transactions and constraints); product search with PostgreSQL full-text plus `pg_trgm` at first, moving to OpenSearch or Meilisearch if relevance needs grow; Redis for sessions and caching; ClickHouse (or BigQuery) for the sales dashboard, fed from PostgreSQL via CDC or nightly loads, so analytics never slow the main database.

## Summary

- JSONB with GIN indexes handles variable attributes; keep core fields as typed columns with constraints.
- PostgreSQL extensions cover full-text, fuzzy, geospatial, vector and time-series needs for many products.
- Choose additional stores (key-value, document, wide-column, columnar, search, graph) from access patterns, consistency, scale and operational cost.

## Key terms

- **JSONB:** PostgreSQL's binary JSON type.
- **GIN index:** An inverted index for multi-valued data.
- **OLTP / OLAP:** Transactional processing / analytical processing.
- **Columnar database:** Stores data by column for fast aggregation.
- **Change data capture (CDC):** Streaming database changes to other systems.
- **System of record:** The authoritative store for data.
