---
title: "Capstone: containerise and ship a real application"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

Take a web application with a database and make it production-ready with containers: a small, secure image, a Compose setup that anyone can start with one command, an automated pipeline that tests and publishes the image, and documentation good enough for a new teammate. The result is a portfolio project that shows employers you can do the whole job.

## Choose your application

Use an app you wrote (in any language) or a small one you build for this project. It must have:

- at least three HTTP routes, including `/health`,
- a PostgreSQL database (or another real database) that stores data,
- at least three automated tests.

## Requirements

**Image**

- Multi-stage Dockerfile with a test stage and a slim final stage.
- Pinned base images, cache-friendly order, `.dockerignore`.
- Runs as a non-root user, exec-form start command, production web server listening on `0.0.0.0`.
- No secrets in the image or the Git history.

**Compose**

- `compose.yaml` with the app, the database (named volume, healthcheck, not published) and `depends_on` with `service_healthy`.
- Configuration through environment variables; `.env.example` committed, `.env` ignored, required variables fail loudly (`${VAR:?}`).
- `compose.override.yaml` (or Compose Watch) for development with fast feedback.
- Restart policies and at least one resource limit.

**Pipeline**

- A GitHub Actions workflow (or another CI system) that, on every push and pull request, builds the test stage and fails on failing tests.
- On `main` and version tags only, builds and pushes the final image to a registry with commit and version tags.

**Operations**

- A vulnerability scan of the final image (Docker Scout, Trivy or similar) with a short note on the findings and what you fixed or why you accepted them.
- A documented backup and restore procedure for the database, which you have actually tested.
- Optional (bonus up to 5 points, total capped at 100): deploy the image to a platform or a server and include the URL, or add a multi-platform build.

## What to hand in

1. A link to the public repository.
2. A `README.md` in the repository with: what the app does; how to start it locally in three commands or fewer; the configuration variables; how CI works and where images are published; how to deploy a specific version and roll back; backup and restore steps.
3. As text: a reflection of 300–500 words on the main decisions you made (base image, image size before and after, security trade-offs, what you would do differently or next, such as Kubernetes).

## How it's graded

| Criterion | Points |
| --- | --- |
| Dockerfile quality: multi-stage, pinned, cached, small, non-root, no secrets | 20 |
| Compose setup: networking by name, volume, healthcheck, env handling, dev override, restart and limits | 20 |
| CI pipeline: tests gate the build; correct tagging; push only from trusted events | 20 |
| Security and operations: scan with actions taken; tested backup and restore | 15 |
| README: a new teammate can run, configure, deploy and roll back | 15 |
| Reflection: clear reasoning about decisions and trade-offs | 10 |
