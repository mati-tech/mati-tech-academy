---
title: Dashboards in BI tools
module: 5
position: 2
minutes: 30
objectives:
  - Connect a BI tool to data and model it
  - Build visuals, filters and drill-downs
  - Share dashboards with the right permissions
skills: [dashboard-development]
sources:
  - title: "Microsoft Learn: Power BI documentation"
    url: https://learn.microsoft.com/en-us/power-bi/
  - title: "Metabase documentation"
    url: https://www.metabase.com/docs/latest/
  - title: "Apache Superset documentation"
    url: https://superset.apache.org/docs/intro
---

## Why this matters

Most business dashboards are built in **business intelligence (BI)** tools rather than code: analysts connect to data, model it, drag charts onto a canvas, and share them with managers. Knowing how these tools think (data sources, models, measures, filters, permissions) lets you build dashboards that are correct, fast and maintainable.

## The landscape

| Tool | Notes |
| --- | --- |
| **Power BI** (Microsoft) | Very widely used; free Desktop app for building, paid licences for sharing; DAX measures |
| **Tableau** (Salesforce) | Strong visual exploration; Tableau Public is free for public data |
| **Looker Studio** (Google) | Free, browser-based, good with Google Sheets, BigQuery, GA4 |
| **Metabase** | Open source, simple questions and dashboards over SQL databases |
| **Apache Superset** | Open-source, SQL-first, scalable |
| **Yandex DataLens** | Common in Russia, free tier, connects to ClickHouse, PostgreSQL and others |
| **Grafana** | Monitoring and time-series dashboards (operations) |

Choose by where your data lives, who will view it, licence costs, data-location rules and your team's skills.

## The workflow

1. **Connect** to sources: databases (PostgreSQL, ClickHouse, SQL Server), files, cloud services. Prefer a prepared table or view over raw operational tables.
2. **Model** the data: a **star schema** with a **fact table** (one row per order, with amounts) and **dimension tables** (date, product, customer, region) joined by keys. One clean model serves many reports.
3. **Define measures** once: total revenue, average order value, conversion rate, with exact formulas (in Power BI as DAX measures, in Metabase/Superset as saved metrics or SQL).
4. **Build visuals**: KPI cards, lines, bars, tables, maps; apply the design rules from modules 1–2 rather than the defaults.
5. **Add interactivity**: slicers/filters (date range, region), cross-filtering between visuals, drill-down (year → month → day, region → city), tooltips, drill-through to detail pages.
6. **Publish and share**.

An example measure in DAX (Power BI):

```text
Revenue = SUM ( Orders[Amount] )
Revenue LY = CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
Revenue YoY % = DIVIDE ( [Revenue] - [Revenue LY], [Revenue LY] )
```

A dedicated **date table** makes time intelligence (year-to-date, last year, rolling periods) reliable.

## Performance

- Import or cache data where possible; for live connections, query aggregated tables.
- Limit visuals per page (each one runs queries).
- Avoid huge tables of raw rows on dashboards; provide drill-through or exports instead.
- Schedule refreshes appropriate to the use (hourly for operations, daily for analysis).

## Sharing and security

- **Permissions** by role; **row-level security** so a regional manager only sees their region.
- Share dashboards, not files; avoid emailing exports of sensitive data.
- Document: data source, refresh time ("Data as of 06:00"), metric definitions, owner and contact, shown on the dashboard.

## Common mistakes

- **Building on raw operational tables** with complex logic in each chart.
- **Defining the same metric differently** in different reports.
- **Accepting default chart styles.**
- **No row-level security** on sensitive data.

## Try it

Plan a Power BI (or Metabase) model and three measures for a bookshop chain with tables of sales, books, stores and dates.

Possible answer: fact table `Sales` (date_key, store_key, book_key, quantity, amount); dimensions `Date`, `Store` (city, region), `Book` (title, genre, author); relationships one-to-many from each dimension to Sales; measures Revenue = SUM(Sales[amount]), Units = SUM(Sales[quantity]), Average price = DIVIDE([Revenue], [Units]), plus Revenue YoY % with a date table; row-level security per region for regional managers.

## Summary

- BI tools connect, model, measure, visualise and share; choose by data, audience, cost and rules.
- Model data as a star schema; define measures once; add filters, drill-down and tooltips.
- Keep dashboards fast, secure with roles and row-level security, and document sources, refresh times and definitions.

## Key terms

- **BI tool:** Software for analysing and visualising business data.
- **Star schema:** A fact table linked to dimension tables.
- **Measure:** A defined calculation such as total revenue.
- **Row-level security:** Restricting which rows each user can see.
- **Drill-through:** Navigating to a detail page for a selected item.
