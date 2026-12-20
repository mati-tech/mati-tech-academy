---
title: Performance, governance and maintenance
module: 6
position: 2
minutes: 25
objectives:
  - Keep dashboards fast and data fresh
  - Define metrics consistently and document them
  - Monitor usage and retire unused dashboards
skills: [dashboard-development]
sources:
  - title: "Microsoft Learn: Optimization guide for Power BI"
    url: https://learn.microsoft.com/en-us/power-bi/guidance/power-bi-optimization
  - title: "dbt: Semantic layer and metrics"
    url: https://docs.getdbt.com/docs/use-dbt-semantic-layer/dbt-sl
  - title: "DAMA International: Data management body of knowledge"
    url: https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/
---

## Why this matters

Building a dashboard is the easy part. Over months, data sources change, numbers stop matching between reports, dashboards get slow, and dozens of unused ones confuse people. Without governance, people stop trusting dashboards and go back to spreadsheets. Maintenance keeps them useful.

## Performance

- **Aggregate upstream**: pre-computed summary tables or materialised views (daily revenue by region) instead of scanning raw rows.
- **Indexes and partitions** in the database on filter columns (date, region).
- **Caching / import modes** in BI tools; incremental refresh for big tables.
- **Fewer, simpler visuals per page**; avoid huge tables.
- Measure load times (BI tools have performance analysers) and set a target (for example under 3 seconds).

## Freshness and reliability

- Schedule refreshes to match decisions (hourly, daily at 06:00).
- Show **"data as of"** on every dashboard.
- Monitor pipelines: alert when a refresh fails or data stops arriving (row counts, last timestamp checks).
- Add **data-quality tests** (no duplicates, no negative amounts, totals match the source) in the pipeline (dbt tests, Great Expectations or SQL checks).

## One definition per metric

"Revenue" in finance may exclude VAT and refunds; in sales it may not. Conflicting numbers destroy trust.

- Keep a **metric catalogue**: name, exact definition and formula, filters, owner, source table, known caveats.
- Implement metrics once in a shared layer: the BI semantic model, dbt metrics or database views, and reuse them everywhere.
- Show definitions in the dashboard (info icons, a glossary page).

## Ownership and lifecycle

- Every dashboard has an **owner** and a purpose recorded in a catalogue.
- **Version control** where possible (Power BI projects, Looker/LookML, code dashboards in Git).
- **Change process**: test changes in a copy or development workspace; tell users about metric changes.
- **Usage monitoring**: most BI tools report views per dashboard; review quarterly, then improve or **retire** dashboards nobody uses (archive rather than delete).
- **Access reviews**: remove people who changed roles; check sensitive data access.

## Common mistakes

- **Different definitions of the same metric** in different dashboards.
- **No freshness indicator**, so people act on stale data.
- **Silent pipeline failures.**
- **Dashboard sprawl**: hundreds of unowned, unused dashboards.

## Try it

Two managers bring different "monthly active users" numbers for October to a meeting. Explain how this happens and what you'd put in place to prevent it.

Possible answer: their dashboards define "active" differently (logged in vs performed an action, calendar month vs last 30 days, time zone, test accounts included). Prevent it with a metric catalogue entry with one owner and exact definition, a single implementation in the semantic layer used by both dashboards, definitions shown on the dashboards, and a data-quality test comparing it with the source.

## Summary

- Keep dashboards fast with upstream aggregation, indexes, caching and simple pages.
- Keep data fresh and trustworthy with scheduled refreshes, "data as of" labels, monitoring and quality tests.
- Govern with one definition per metric, owners, version control, change processes, usage reviews and access reviews.

## Key terms

- **Materialised view:** A stored query result refreshed periodically.
- **Data freshness:** How recent the data is.
- **Metric catalogue:** Documented, agreed metric definitions.
- **Semantic layer:** Shared definitions of metrics used by tools.
- **Dashboard sprawl:** Too many unmanaged dashboards.
