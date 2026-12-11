---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Put a complete containerised app together from Dockerfile to deployment
  - Show the course outcomes in a final quiz
skills: [docker-containers, container-images, docker-compose, container-security]
sources:
  - title: "Docker documentation: Get started"
    url: https://docs.docker.com/get-started/
  - title: "Docker documentation: Building best practices"
    url: https://docs.docker.com/build/building/best-practices/
---

## You've reached the end

You started by running `hello-world`. Now you can package your own apps as images, run several services together with Compose, keep data safe, secure and debug containers, publish images from CI and decide how to deploy them. This lesson reviews the course with one complete project; then a final quiz checks that it has stuck, and the capstone puts everything into practice.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Containers | Explain containers vs VMs; install Docker; read image names, tags and digests; choose trustworthy images |
| 2. Running containers | Run, inspect, stop and remove containers; publish ports safely; configure with environment variables; keep data with volumes and bind mounts |
| 3. Building images | Write Dockerfiles; order layers for caching; use `.dockerignore`; build small images with multi-stage builds |
| 4. Multi-container apps | Connect containers on networks by name; describe apps in `compose.yaml`; use healthchecks, `.env`, overrides, watch and profiles |
| 5. Production habits | Run as non-root; keep secrets out of images; scan and update; publish to registries; debug with a routine |
| 6. Beyond | Build, test and push in CI; deploy and roll back by tag; explain orchestration and Kubernetes |

## The whole picture in one project

```text
shop-api/
├── app.py
├── requirements.txt
├── tests/
├── Dockerfile
├── .dockerignore
├── compose.yaml
├── compose.override.yaml
├── .env.example
└── .github/workflows/image.yml
```

```dockerfile
# Dockerfile
FROM python:3.13-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

FROM base AS test
RUN pip install --no-cache-dir pytest && pytest -q

FROM base AS final
RUN useradd --create-home --uid 10001 appuser
USER appuser
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

```yaml
# compose.yaml
services:
  api:
    build:
      context: .
      target: final
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD:?missing}@db:5432/shop
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

  db:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?missing}
      POSTGRES_DB: shop
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      retries: 10
    restart: unless-stopped

volumes:
  pgdata:
```

Read it and check you can explain each decision: pinned slim base; dependencies before code for caching; a test stage that CI builds with `--target test`; a non-root user; exec-form `CMD` on `0.0.0.0`; the database reached by service name, unpublished, with a named volume and a healthcheck; the password from an ignored `.env`. The CI workflow from lesson 6.1 then builds, tests, tags with the commit and version, and pushes; deployment runs an exact tag.

## Where to go next

- **Kubernetes** in depth (a dedicated course), or a managed container platform.
- **CI/CD and DevOps** practices: infrastructure as code, monitoring and logging.
- **Linux and networking** fundamentals, which make container problems much easier to understand.

## Common mistakes to avoid from now on

- `latest` tags, root users and secrets in images.
- `localhost` between containers.
- Data without volumes, and `down -v` or `prune` without thinking.
- Guessing instead of reading logs and exit codes.

## Try it

Take a small project of your own (or the `hello-api` app from module 3) and, without looking back, write its Dockerfile, `.dockerignore` and `compose.yaml` with a database. Then compare with the example above and the lessons.

## Summary

- Images package apps; containers run them; Compose connects them; registries share them; CI builds them; platforms or orchestrators run them in production.
- Good habits: pin versions, cache-friendly layers, small images, non-root, no secrets in images, healthchecks, volumes for data, exact tags for deployment.

## Key terms

- **Containerisation:** Packaging an application and its dependencies as a container image.
- **Image pipeline:** The automated path from commit to tested, tagged, published image.
