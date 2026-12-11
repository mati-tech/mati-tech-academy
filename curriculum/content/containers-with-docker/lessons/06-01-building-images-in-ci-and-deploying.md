---
title: Building images in CI and deploying
module: 6
position: 1
minutes: 35
objectives:
  - Build, test and push images automatically with GitHub Actions
  - Tag images from Git commits and releases
  - Deploy an image to a server or a hosting platform
  - Roll back to a previous image
skills: [continuous-integration, container-images]
sources:
  - title: "Docker documentation: GitHub Actions"
    url: https://docs.docker.com/build/ci/github-actions/
  - title: "GitHub Docs: Publishing Docker images"
    url: https://docs.github.com/en/actions/use-cases-and-examples/publishing-packages/publishing-docker-images
  - title: "Render documentation: Docker on Render"
    url: https://render.com/docs/docker
---

## Why this matters

Building and pushing images by hand from a laptop is slow and unreliable: someone forgets the tests, builds from uncommitted code, or uses the wrong architecture. **Continuous integration (CI)** builds the image the same way for every change, runs the tests inside it, and publishes it only when everything passes. Then deployment means "run that exact image".

## A GitHub Actions workflow

Save as `.github/workflows/image.yml`:

```yaml
name: image

on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:

permissions:
  contents: read
  packages: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run tests in the image
        run: |
          docker build --target test -t app:test .

      - uses: docker/setup-buildx-action@v3

      - uses: docker/login-action@v3
        if: github.event_name != 'pull_request'
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - id: meta
        uses: docker/metadata-action@v5
        with:
          images: ghcr.io/${{ github.repository }}
          tags: |
            type=sha
            type=semver,pattern={{version}}
            type=ref,event=branch

      - uses: docker/build-push-action@v6
        with:
          context: .
          push: ${{ github.event_name != 'pull_request' }}
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

What it does:

- **Tests first:** builds the `test` stage from lesson 3.3; if pytest fails, the build fails and nothing is pushed.
- **Pull requests** build (to prove the Dockerfile works) but don't push.
- **Login** uses the automatic `GITHUB_TOKEN`; the `packages: write` permission lets it push to ghcr.io. No personal token is stored anywhere.
- **metadata-action** creates tags: `sha-<commit>` for every build, `main` for the branch, and `1.2.3` when you push a Git tag `v1.2.3`.
- **cache-from/cache-to `type=gha`** keeps the layer cache between runs, so unchanged layers aren't rebuilt.

Notes: ghcr.io image names must be lowercase, so a repository called `My-App` needs a lowercase name written out. The action versions shown (`@v3`, `@v5`, `@v6`) were current major versions at the time of writing; check each action's page for newer ones.

For multi-architecture images, add `docker/setup-qemu-action` before Buildx and `platforms: linux/amd64,linux/arm64` to build-push-action.

## Deploying the image

**To your own server with Compose.** The production `compose.yaml` uses the image instead of `build:`:

```yaml
services:
  api:
    image: ghcr.io/mati-tech/shop-api:${API_TAG:?set API_TAG}
    restart: unless-stopped
    env_file: .env.production
```

```bash
# on the server
export API_TAG=sha-3f2a9c1
docker compose pull
docker compose up -d
```

Compose recreates only containers whose image or configuration changed. Put a reverse proxy (nginx, Caddy, Traefik) in front for HTTPS.

**To a platform.** Services such as Render, Fly.io, Google Cloud Run or Azure Container Apps can either build your Dockerfile from the Git repository or deploy a pre-built image from a registry. They handle HTTPS, restarts and health checks for you. Render, for example, detects a `Dockerfile` and builds it, or can deploy an image from a registry; the app must listen on the port the platform gives it (often in the `PORT` variable).

**Database migrations** should run as a separate, one-off step before the new version takes traffic (for example `docker compose run --rm api flask db upgrade`), not silently on every container start in several replicas at once.

## Rolling back

Because every build has its own immutable tag, a rollback is just deploying the previous tag:

```bash
export API_TAG=sha-81b0e7d    # the last good build
docker compose up -d
```

Keep a record of which tag is deployed (a release note, the platform's deploy history). Database changes make rollbacks harder: prefer migrations that the previous version can still work with.

## Common mistakes

- **Pushing from pull requests of forks**, which could publish untrusted code. Push only from `main` and tags.
- **Storing a personal token as a secret** when `GITHUB_TOKEN` would do.
- **Deploying `latest`**, then not knowing what's running.
- **No tests in the pipeline**: CI then just automates shipping bugs.
- **Running migrations in every container's start command** with several replicas.

## Try it

1. A developer pushes the Git tag `v2.1.0` on commit `4e5f6a7`. Which image tags does the workflow publish?
2. Version `sha-4e5f6a7` has a serious bug in production. Describe the rollback.

Possible answers: 1. `ghcr.io/OWNER/REPO:2.1.0` and `ghcr.io/OWNER/REPO:sha-4e5f6a7` (the branch tag only appears for branch pushes). 2. Set the deployed tag back to the previous good one (for example `API_TAG=sha-1a2b3c4`), run `docker compose pull && docker compose up -d` (or redeploy that image on the platform), confirm the app is healthy, then fix the bug in a new commit.

## Summary

- CI builds the image for every change, runs the tests inside it, and pushes only from trusted events.
- `metadata-action` creates commit and version tags; `GITHUB_TOKEN` logs in to ghcr.io.
- Deploy exact tags with Compose on a server, or let a platform run your image.
- Rollback means deploying the previous tag; plan migrations so that stays possible.

## Key terms

- **Continuous integration (CI):** Automatically building and testing every change.
- **Workflow:** A GitHub Actions automation defined in YAML.
- **GITHUB_TOKEN:** A short-lived token GitHub creates for each workflow run.
- **Rollback:** Returning to a previous known-good version.
- **Reverse proxy:** A server in front of apps that handles HTTPS and routes requests.
