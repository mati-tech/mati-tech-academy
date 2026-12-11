---
title: Multi-stage builds and small images
module: 3
position: 3
minutes: 30
objectives:
  - Explain why small images are faster and safer
  - Write a multi-stage Dockerfile that leaves build tools behind
  - Build a front-end with Node and serve it with nginx
  - Choose a suitable base image
skills: [container-images]
sources:
  - title: "Docker documentation: Multi-stage builds"
    url: https://docs.docker.com/build/building/multi-stage/
  - title: "Docker documentation: Building best practices"
    url: https://docs.docker.com/build/building/best-practices/
---

## Why this matters

Building software often needs heavy tools: compilers, Node.js, development headers. Running it usually doesn't. If those tools stay in the final image, it's bigger (slower to push, pull and start) and contains more software that might have vulnerabilities. **Multi-stage builds** let you build with everything and ship only what's needed.

## The idea

A multi-stage Dockerfile has several `FROM` lines. Each starts a new **stage**. A later stage can copy files from an earlier one with `COPY --from=STAGE`. Only the **last** stage becomes the image (unless you choose another with `--target`); everything else is left behind.

## Example 1: a front-end served by nginx

A React or Vue app is built with Node into static files in `dist/`. Serving those files needs only a web server:

```dockerfile
# Stage 1: build
FROM node:22-slim AS build
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: serve
FROM nginx:1.27-alpine
COPY --from=build /src/dist /usr/share/nginx/html
EXPOSE 80
```

The final image contains nginx and the built files, not Node, not `node_modules`, not your source code. It's typically a few tens of megabytes instead of several hundred.

## Example 2: Python with compiled dependencies

Some Python packages need a compiler to install. Install them in a build stage into a **virtual environment**, then copy only the environment:

```dockerfile
FROM python:3.13-slim AS build
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential \
 && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.13-slim
ENV PATH="/opt/venv/bin:$PATH"
COPY --from=build /opt/venv /opt/venv
WORKDIR /app
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

The compiler stays in the `build` stage. This works because both stages use the same base image, so the virtual environment's paths and Python version match.

Useful extras:

- `docker build --target build -t myapp:debug .` builds only up to the named stage, handy for debugging or running tests in the build stage.
- Stages that the final stage doesn't need are skipped by BuildKit, Docker's default builder, so a `test` stage only runs when you target it.

## Choosing a base image

| Base | Size | Notes |
| --- | --- | --- |
| `python:3.13` | Large | Full Debian with compilers; good for build stages |
| `python:3.13-slim` | Small | Good default for running Python apps |
| `python:3.13-alpine` | Very small | musl C library; some packages need compiling or behave differently |
| Distroless / scratch | Tiny | No shell or package manager; for static binaries (such as Go) or advanced setups |

Smaller isn't automatically better: an image you can't debug, or that breaks your dependencies, costs more than a few megabytes. `-slim` with a multi-stage build is a good balance for most Python apps.

## Common mistakes

- **Copying the whole build stage** (`COPY --from=build / /`) and bringing everything back.
- **Different bases in build and final stages** for compiled or virtual-environment files, causing missing libraries or wrong Python versions.
- **Forgetting the stage name.** `COPY --from=build` needs `AS build` on the matching `FROM`.
- **Chasing size over everything.** Pick the smallest base that runs your app reliably.

## Try it

1. Why is the front-end image in example 1 much smaller than `node:22-slim`?
2. Add a `test` stage to example 2 that installs pytest and runs the tests, and show the command that runs it.

Possible answers: 1. The final stage starts from nginx and copies only `dist/`; Node and `node_modules` stay in the discarded build stage. 2. After the build stage, add `FROM build AS test`, `WORKDIR /app`, `COPY . .`, `RUN pip install --no-cache-dir pytest && pytest`. Run it with `docker build --target test .`. The final stage doesn't depend on it, so normal builds skip it.

## Summary

- Multi-stage builds use several `FROM`s; only the last stage ships.
- `COPY --from=stage` copies just the results you need.
- Build with full tools, run on a slim base; use matching bases when copying environments.
- `--target` builds a specific stage, useful for tests and debugging.

## Key terms

- **Stage:** A part of a Dockerfile starting with `FROM`.
- **Multi-stage build:** A Dockerfile whose final image copies results from earlier stages.
- **BuildKit:** Docker's default build engine.
- **Distroless:** Minimal images with only the app's runtime, no shell or package manager.
