---
title: Ship it
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

Deploy one of your APIs.

1. Write a Dockerfile (slim base, non-root user, `fastapi run` or Uvicorn without reload) and a `compose.yaml` with PostgreSQL for local production-like testing. Run the migrations and show the API working in Compose.
2. Add `/health` and `/health/ready` (database check).
3. Deploy to a platform of your choice (free tiers are fine) with a managed PostgreSQL database. Configure secrets in the platform, run migrations as a pre-deploy step, and set the health check path.
4. Show over HTTPS: `/health` returns 200; a user can register, log in and call a protected endpoint; `/docs` loads (or explain why you disabled it).
5. Describe how you would roll back a broken release, and how you keep migrations compatible with rollback.

## What to hand in

The public URL (if still running), a link to the repository, screenshots or command output for each step (no secrets), and your rollback description.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct Dockerfile and working Compose setup | 4 |
| Health and readiness endpoints | 2 |
| Successful deployment with secrets and migrations configured properly | 5 |
| End-to-end check over HTTPS | 2 |
| Sound rollback plan | 2 |
