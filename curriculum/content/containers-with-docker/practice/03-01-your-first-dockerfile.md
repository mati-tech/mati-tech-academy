---
title: Containerise a web app
kind: homework
submit: [link, text]
points: 20
minutes: 90
---

## Task

Containerise a small web app of your own, or write one: a Flask (or FastAPI, Express, etc.) app with at least two routes, `/` and `/health`, where `/` shows a value read from an environment variable `APP_NAME`.

1. Pin your dependencies in `requirements.txt` (or `package-lock.json`).
2. Write a `Dockerfile` that:
   - uses a pinned, slim official base image,
   - installs dependencies **before** copying the code,
   - runs the app with a production server (for Python: Gunicorn) in **exec form**, listening on `0.0.0.0`.
3. Write a `.dockerignore` that excludes at least `.git`, virtual environments, caches and `.env`.
4. Build it as `myapp:1.0`, run it with a published port and `APP_NAME` set, and call both routes with `curl` or a browser.
5. Change one line of code and rebuild. Paste the build output and point out which steps were `CACHED`.
6. Run `docker history myapp:1.0` and name the largest layer.

## What to hand in

A link to a public Git repository with the code, `Dockerfile` and `.dockerignore`, plus a text answer with the commands, the responses from both routes, the rebuild output from step 5 and your answer for step 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| App works with environment-variable configuration and two routes | 4 |
| Dockerfile: pinned slim base, cache-friendly order, exec form, 0.0.0.0, production server | 7 |
| Sensible .dockerignore | 3 |
| Image built and run; routes tested | 3 |
| Caching and layers explained from real output | 3 |
