---
title: Data platforms and analytics
module: 3
position: 2
minutes: 30
objectives:
  - Describe data lakes, warehouses and lakehouses
  - Design batch and streaming data pipelines with managed services
  - Govern access to analytical data and control its cost
skills: [cloud-solution-architecture]
sources:
  - title: "AWS: What is a data lake?"
    url: https://aws.amazon.com/what-is/data-lake/
  - title: "Google Cloud: BigQuery overview"
    url: https://cloud.google.com/bigquery/docs/introduction
  - title: "Microsoft Fabric documentation"
    url: https://learn.microsoft.com/en-us/fabric/
  - title: "Apache Iceberg"
    url: https://iceberg.apache.org/
---

## Why this matters

Operational databases run the business; analytics helps understand and improve it: which courses students drop, which products sell in which region, how a ministry's programme performs. Running heavy analytical queries on the production database slows it for users. Cloud data platforms separate analytics, scale to huge data sets and charge per use, but need good design to stay governed and affordable.

## Building blocks

- **Data lake:** cheap object storage holding raw and processed data in open file formats (Parquet, plus table formats like **Apache Iceberg** or Delta Lake that add transactions and schema evolution).
- **Data warehouse:** a managed analytical database with columnar storage and SQL: **BigQuery**, **Amazon Redshift**, **Snowflake**, **Azure Synapse / Microsoft Fabric warehouse**. Fast aggregations over billions of rows.
- **Lakehouse:** warehouse-style SQL and governance directly over open table formats in the lake (Databricks, Fabric, BigQuery with BigLake, Athena/Redshift on Iceberg).
- **Processing:** SQL in the warehouse (with **dbt** for tested, versioned transformations), Spark (EMR, Dataproc, Databricks, Glue), or serverless query engines (Athena).
- **BI and dashboards:** Looker, Power BI, QuickSight, Metabase, Superset.

## Pipelines

```text
sources                    ingestion                         storage & transformation            use
PostgreSQL (CDC) ──┐
SaaS (CRM, ads)  ──┼─► managed connectors / Kafka / ─► lake (raw) ─► cleaned ─► modelled ─► BI dashboards
app events       ──┤   Kinesis / Pub/Sub / Data Factory    (bronze)    (silver)   (gold)      ML features
files (CSV)      ──┘                                                                           exports, APIs
```

- **Batch:** load every hour or night (ELT: load raw first, transform inside the warehouse).
- **Streaming:** events flow continuously (Kinesis, Pub/Sub, Event Hubs, Kafka) into the warehouse (BigQuery streaming, Snowpipe Streaming) for near-real-time dashboards.
- **Orchestration:** schedule and monitor pipelines (Airflow / Cloud Composer / MWAA, Dagster, Data Factory).
- The **medallion** layering (raw/bronze → cleaned/silver → business-ready/gold) keeps raw data for reprocessing and gives analysts trusted tables.

## Governance and quality

- **Catalogue and lineage:** know what data exists, where it came from and who owns it (AWS Glue Data Catalog / DataZone, Microsoft Purview, Dataplex, open-source DataHub).
- **Access control:** least privilege by dataset; **column- and row-level security** (hide national ID numbers, restrict a region manager to their region); **masking** of personal data.
- **Data quality tests** in pipelines (dbt tests, Great Expectations): row counts, uniqueness, nulls, freshness.
- **Retention** and deletion rules, including user deletion requests (privacy).

## Cost control

Warehouses charge for storage and, above all, **compute/queries**:

- Partition and cluster tables (by date, region) so queries scan less data; avoid `SELECT *`.
- Set budgets, per-user/per-query limits, and query cost visibility (BigQuery shows bytes scanned before running).
- Use slot/capacity commitments for steady heavy use; on-demand for occasional use.
- Expire or tier old raw data.

## Common mistakes

- **Analytics on the production database**, slowing users.
- **A "data swamp":** a lake with no catalogue, ownership or quality.
- **Personal data copied everywhere** without masking or access control.
- **Unpartitioned tables and `SELECT *`** producing surprise bills.

## Try it

1. A Ministry of Education wants weekly dashboards on student attendance from 3,000 schools' systems, with district managers seeing only their district. Outline the platform.
2. Why keep raw data in the lake even after it's transformed?

Possible answers: 1. Ingest daily attendance exports or CDC into the lake (raw zone) with a managed ingestion service; transform with dbt in the warehouse into clean attendance tables partitioned by date and district; data quality tests and freshness alerts; BI dashboards with row-level security by district and masked student identifiers; a catalogue with owners and retention rules. 2. To reprocess when transformation logic changes or bugs are found, to audit what was received, and to support new questions without re-ingesting from source systems.

## Summary

- Lakes (object storage, open table formats), warehouses (managed columnar SQL) and lakehouses serve analytics separately from operational databases.
- Batch and streaming pipelines with ELT, medallion layers and orchestration.
- Govern with catalogues, lineage, fine-grained access control, masking, quality tests and retention.
- Control cost with partitioning, query limits and the right pricing model.

## Key terms

- **Data lake:** Object storage holding data in open formats for analytics.
- **Data warehouse:** A managed database optimised for analytical queries.
- **Lakehouse:** Warehouse capabilities over open table formats in a lake.
- **ELT:** Extract, load, then transform inside the warehouse.
- **Medallion architecture:** Bronze, silver and gold data layers.
- **Row-level security:** Restricting which rows each user can see.
