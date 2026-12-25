---
title: Build a replica and fail over
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Set up a primary and a streaming standby (containers or VMs) and show replication in `pg_stat_replication`.
2. Generate write load and measure replication lag in bytes and seconds.
3. Switch to synchronous replication and measure the change in commit latency.
4. Simulate primary failure, promote the standby, reconnect an application (or `psql` with a multi-host connection string), and describe how you'd prevent split brain.

## What to hand in

A link to your configuration and scripts, and a text answer with outputs, measurements and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working replication | 4 |
| Lag measurements | 3 |
| Synchronous comparison | 4 |
| Failover and split-brain discussion | 4 |
