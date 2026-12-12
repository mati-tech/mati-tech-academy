---
title: Deploying an API
module: 6
position: 1
minutes: 30
objectives:
  - Prepare an API for production configuration
  - Containerise a FastAPI app with Docker
  - Run it with a production server and health checks
  - Deploy it to a platform and run migrations safely
skills: [api-testing-deployment]
sources:
  - title: "FastAPI: Deployment concepts"
    url: https://fastapi.tiangolo.com/deployment/concepts/
  - title: "FastAPI: FastAPI in containers – Docker"
    url: https://fastapi.tiangolo.com/deployment/docker/
  - title: "Render documentation: Deploy a FastAPI app"
    url: https://render.com/docs/deploy-fastapi
---

## Why this matters

An API on your laptop helps nobody. Deploying means running it reliably for real users: always on, over HTTPS, restarted when it crashes, configured per environment, with its database migrated and its logs visible. The steps are standard and, done once properly, repeatable for every project.

## Production readiness checklist

- **Configuration from the environment** (lesson 3.3): `DATABASE_URL`, `SECRET_KEY`, `CORS_ORIGINS`; nothing secret in Git.
- **Debug off**, no auto-reload, structured logs to standard output.
- **A health endpoint** (`/health`) that the platform can check; optionally a deeper check that the database responds.
- **HTTPS** everywhere (the platform or a reverse proxy terminates TLS).
- **Migrations** applied before the new version serves traffic (lesson 3.2).
- **Pinned dependencies** in `requirements.txt`.

## A Dockerfile

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000
CMD ["fastapi", "run", "app/main.py", "--port", "8000", "--workers", "2"]
```

(Explained in the Containers with Docker course: a slim base, dependencies before code for caching, a non-root user, exec-form `CMD`.) `fastapi run` starts Uvicorn in production mode, listening on `0.0.0.0`. Equivalent: `uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2`.

**Workers** are separate processes; each can handle many concurrent async requests. A common starting point is one or two workers per CPU core; on container platforms that scale by adding containers, one worker per container is also common. If the platform sets a `PORT` environment variable, use it: `CMD ["sh", "-c", "fastapi run app/main.py --port ${PORT:-8000}"]`.

Behind a reverse proxy or load balancer, run Uvicorn with `--proxy-headers` (and `--forwarded-allow-ips` for the proxy's address) so the app sees the real client IP and HTTPS scheme.

## Local production-like run with Compose

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+psycopg://shop:${DB_PASSWORD:?missing}@db:5432/shop
      SECRET_KEY: ${SECRET_KEY:?missing}
    depends_on:
      db:
        condition: service_healthy
  db:
    image: postgres:17
    environment:
      POSTGRES_USER: shop
      POSTGRES_PASSWORD: ${DB_PASSWORD:?missing}
      POSTGRES_DB: shop
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U shop"]
      interval: 5s
      retries: 10
volumes:
  pgdata:
```

## Deploying to a platform

Platforms such as Render, Fly.io, Railway, Google Cloud Run or a regional cloud provider can build your Dockerfile (or detect a Python app) from your Git repository:

1. Create a managed PostgreSQL database and copy its **internal** connection URL into the service's `DATABASE_URL` setting.
2. Set `SECRET_KEY` and other secrets in the platform's environment settings, not in code.
3. Set the health check path to `/health`.
4. Run migrations as a **pre-deploy command** (for example `alembic upgrade head`), so they run once per release, before the new version takes traffic.
5. Connect the repository with automatic deploys after CI passes.
6. Add your domain; the platform issues the TLS certificate.

After deploying, check: `/health` returns 200 over HTTPS; logs show requests; a test user can register, log in and use the API; CORS works from the real front end.

## Operating it

- Watch **logs** (structured, with request IDs, without secrets) and **metrics**: request rate, error rate, latency (Cloud course, monitoring lesson).
- Set **alerts** for error spikes and failing health checks.
- Back up the database and test restores.
- Roll back by redeploying the previous version if a release breaks; keep migrations backward-compatible so that's possible.

## Common mistakes

- **`fastapi dev` or `--reload` in production.**
- **Secrets baked into images or committed.**
- **Migrations run by every worker at start-up**, racing each other.
- **Listening on 127.0.0.1** inside a container.
- **No health check**, so the platform keeps sending traffic to a broken instance.

## Try it

1. Write a `/health/ready` endpoint that returns 200 only if a `SELECT 1` on the database succeeds, and 503 otherwise.
2. List the environment variables your shop API needs in production and which are secret.

Possible answers: 1. A `def` endpoint with `SessionDep` that runs `session.exec(text("SELECT 1"))` (with `from sqlalchemy import text`) inside `try`; on success return `{"status": "ready"}`, and on exception raise `HTTPException(503, "database unavailable")`. 2. `DATABASE_URL` (secret: contains the password), `SECRET_KEY` (secret), `ACCESS_TOKEN_MINUTES` (not secret), `CORS_ORIGINS` (not secret), plus any provider keys such as an email API key (secret).

## Summary

- Production APIs read configuration from the environment, run without debug, expose health checks and use HTTPS.
- A slim, non-root Docker image runs `fastapi run` or Uvicorn with workers.
- Platforms build from Git, inject secrets, run migrations before release and handle TLS.
- Monitor logs and metrics, alert, back up, and keep rollbacks possible.

## Key terms

- **Production server:** A server configuration for real traffic (no reload, several workers).
- **Worker process:** A separate server process handling requests.
- **Health check:** An endpoint the platform polls to decide if an instance is healthy.
- **Pre-deploy command:** A step run once before a new release takes traffic.
- **Reverse proxy:** A server in front of the app handling TLS and routing.
