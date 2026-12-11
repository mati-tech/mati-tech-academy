---
title: Compose a two-service app
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Extend your web app so it uses PostgreSQL (for example, a visit counter or a small notes list stored in a table), then describe everything in Compose.

1. The app reads its database connection from an environment variable `DATABASE_URL` and retries the connection for a few seconds on start-up.
2. Write `compose.yaml` with services `api` (built from your Dockerfile) and `db` (`postgres:17`):
   - the API connects to the database **by service name**,
   - the database has a **named volume**, a **healthcheck** with `pg_isready`, and **no published port**,
   - the API waits with `depends_on: condition: service_healthy`,
   - the database password comes from `.env` via `${...:?...}`; commit only `.env.example`.
3. Add a `compose.override.yaml` for development that bind-mounts the code (or uses Compose Watch) and publishes the database on `127.0.0.1` only.
4. Show `docker compose up -d`, `docker compose ps` (both healthy/running), a request that writes data, then `docker compose down` and `up -d` again, and prove the data is still there.
5. Explain in a short paragraph what `docker compose down -v` would have done.

## What to hand in

A link to the repository and a text answer with the commands and the important output.

## How it's graded

| Criterion | Points |
| --- | --- |
| App uses DATABASE_URL and handles a slow-starting database | 3 |
| compose.yaml: service names, volume, healthcheck, no public DB port, depends_on condition | 7 |
| Secrets via .env with only .env.example committed | 3 |
| Development override that is clearly separate | 3 |
| Data persistence demonstrated and down -v explained | 4 |
