---
title: Inspect and tune a PostgreSQL server
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. Install PostgreSQL 16 or later locally (or in a container) and record its version, data directory, and the processes it runs.
2. Query `pg_settings` for `shared_buffers`, `work_mem`, `effective_cache_size`, `max_connections`, `wal_level` and `checkpoint_timeout`: record the values and each setting's context.
3. Propose tuned values for a server with 16 GB RAM and 4 cores running a web application, and explain each choice.
4. Apply two of them with `ALTER SYSTEM`, showing which needed a reload and which a restart, and how you confirmed the new values.

## What to hand in

A link to your notes or scripts, and a text answer with the outputs, proposed values and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Accurate inspection of the server | 4 |
| Correct use of setting contexts | 3 |
| Well-reasoned tuning proposals | 5 |
| Clear evidence of applied changes | 3 |
