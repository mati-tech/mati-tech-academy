---
title: Building and versioning artifacts
module: 3
position: 1
minutes: 30
objectives:
  - Version software with semantic versioning, Git tags and commit SHAs
  - Build once and promote the same artifact through all environments
  - Tag container images immutably and make builds reproducible
skills: [continuous-delivery]
sources:
  - title: "Semantic Versioning 2.0.0"
    url: https://semver.org/
  - title: "Docker Docs: Manage tags and labels with GitHub Actions"
    url: https://docs.docker.com/build/ci/github-actions/manage-tags-labels/
  - title: "Reproducible Builds"
    url: https://reproducible-builds.org/
---

## Why this matters

"Which version is running in production?" must have an exact answer, and "roll back to yesterday's version" must be one command. That's only possible when every build produces a uniquely versioned, immutable artifact, and the same artifact that was tested is the one deployed.

## Artifacts

An **artifact** is the deployable output of a build: a container image, a Python wheel, a JAR, an npm package, a mobile app bundle, a static site archive. It should be:

- **Built once** in CI, never rebuilt per environment.
- **Immutable**: a version, once published, never changes.
- **Traceable**: you can find the commit, pipeline run and dependencies that produced it.
- **Configured at runtime** with environment variables or config, so one artifact works in dev, staging and production.

```text
commit 3f9c2a1 ─► build once ─► image shop-api@sha256:ab12… ─► staging ─► production
                                       (same bytes everywhere)
```

Rebuilding for production means production runs something that wasn't tested (different dependency versions, different base image patch).

## Version numbers

**Semantic versioning** `MAJOR.MINOR.PATCH` (for example `2.4.1`):

- **MAJOR:** breaking changes for users of an API or library.
- **MINOR:** new, backward-compatible features.
- **PATCH:** backward-compatible fixes.
- Pre-releases: `2.5.0-rc.1`.

For applications deployed continuously, many teams use the **commit SHA** or a build number (`2026.03.14-417`, `main-3f9c2a1`) instead, because nobody consumes them as a library. Libraries and public APIs should use semver.

Release by **Git tag**: tagging `v2.4.1` triggers the release pipeline, so versions match commits exactly.

```yaml
on:
  push:
    tags: ["v*.*.*"]
```

## Tagging container images

```yaml
      - uses: docker/metadata-action@v5
        id: meta
        with:
          images: ghcr.io/mati-tech/shop-api
          tags: |
            type=sha,format=long
            type=semver,pattern={{version}}
            type=semver,pattern={{major}}.{{minor}}
            type=ref,event=branch
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
```

This gives the image tags like `sha-3f9c2a1…`, `2.4.1`, `2.4` and `main`, plus OCI labels recording the source repository and commit. Deploy by **immutable tag or digest** (`@sha256:…`), never `latest`, so a deployment always refers to exactly one image. Many registries can make tags immutable.

## Reproducible, trustworthy builds

- **Lock dependencies** (`poetry.lock`, `package-lock.json`, `requirements.txt` with hashes, `go.sum`) and install from the lock file (`npm ci`, `pip install --require-hashes`).
- **Pin base images and build tools** (by version, ideally digest; update them deliberately with Renovate/Dependabot).
- **Build in CI**, not on laptops, from a clean checkout.
- Record **build metadata**: commit, pipeline run, build time (as labels or a `/version` endpoint), so production can tell you what it is.

```python
# a /version endpoint reading values injected at build time
import os
VERSION = {"version": os.getenv("APP_VERSION", "dev"), "commit": os.getenv("GIT_SHA", "unknown")}
```

## Common mistakes

- **Rebuilding per environment.**
- **`latest` in deployments**, so nobody knows what's running and rollbacks are guesswork.
- **Mutable tags** overwritten with different content.
- **Unlocked dependencies**, so two builds of the same commit differ.

## Try it

1. Your staging tests passed, then the production pipeline ran `npm install` and built again; production broke. What happened and how do you prevent it?
2. Choose a versioning scheme for (a) an internal web service deployed 10 times a day; (b) a Python library used by other teams.

Possible answers: 1. The production build resolved different dependency versions (or a new base image) than the tested build. Build the artifact once, push it with an immutable tag, and promote that exact image/digest to production; install from lock files. 2. (a) Commit SHA or date-build number tags, with deployments by digest; (b) semantic versioning with Git tags and a changelog, so consumers know when changes break them.

## Summary

- Build an immutable, traceable artifact once and promote it everywhere; configure at runtime.
- Use semver for libraries and APIs; commit SHAs or build numbers are fine for continuously deployed apps; release by Git tag.
- Tag images with SHA and versions, deploy by immutable tag or digest, never `latest`.
- Lock dependencies and pin base images for reproducible builds; expose build metadata.

## Key terms

- **Artifact:** The deployable output of a build.
- **Semantic versioning:** MAJOR.MINOR.PATCH versions signalling the kind of change.
- **Immutable tag:** A tag that can't be changed to point to different content.
- **Image digest:** A content hash uniquely identifying an image.
- **Lock file:** A file pinning exact dependency versions.
- **Build once, deploy many:** Promoting one artifact through all environments.
