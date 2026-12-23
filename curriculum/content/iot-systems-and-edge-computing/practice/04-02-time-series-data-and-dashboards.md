---
title: Time-series storage and a dashboard
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Store and visualise IoT data for at least 10 simulated devices over at least a week.

1. Create a time-series schema in TimescaleDB, InfluxDB or plain PostgreSQL (with timestamps in UTC and a device metadata table).
2. Load data that includes gaps, duplicates and implausible values; deduplicate with upserts and filter implausible values.
3. Create downsampled aggregates (continuous aggregates or scheduled queries) and a retention policy.
4. Build a dashboard (Grafana or similar) with a status panel (online/offline, last seen), per-device charts with thresholds, and a data-quality panel.
5. Explain who the dashboard is for and what decisions it supports.

## What to hand in

A repository link with schema and scripts, dashboard screenshots, and a text explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Schema, UTC handling and metadata | 3 |
| Cleaning and deduplication | 4 |
| Aggregates and retention | 4 |
| Decision-oriented dashboard | 4 |
