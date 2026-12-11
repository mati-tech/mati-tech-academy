---
title: "Images, containers and registries"
module: 1
position: 3
minutes: 25
objectives:
  - Read an image name with registry, repository and tag
  - Pull, list and remove images
  - Explain why pinning tags matters and what a digest is
  - Choose trustworthy base images
skills: [container-images]
sources:
  - title: "Docker documentation: What is an image?"
    url: https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/
  - title: "Docker documentation: What is a registry?"
    url: https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-registry/
---

## Why this matters

Every container starts from an image, and images come from registries. Knowing how image names work, and which images to trust, prevents "it suddenly broke" surprises and security problems.

## Image names

A full image name looks like this:

```text
registry/namespace/repository:tag
ghcr.io/mati-tech/shop-api:1.4.2
```

- **Registry:** the server that stores images. If you leave it out, Docker uses Docker Hub (`docker.io`).
- **Namespace/repository:** who owns it and what it is. Official Docker Hub images such as `python` or `nginx` have no visible namespace (it's `library` behind the scenes).
- **Tag:** a version label. If you leave it out, Docker uses `latest`.

So `nginx` means `docker.io/library/nginx:latest`.

**`latest` is just a name**, not a promise of "newest" or "stable". It moves when the publisher pushes a new version, so the same Dockerfile can produce a different result next month. For real projects, **pin a specific tag** such as `python:3.13-slim` or `postgres:17`.

A tag can still be moved by the publisher. A **digest** (`sha256:...`) identifies the exact content and never changes. You can pull by digest (`python:3.13-slim@sha256:...`) when you need a perfectly repeatable build.

Many images offer **variants** in their tags: `-slim` (Debian with fewer packages), `-alpine` (very small Alpine Linux base). Smaller images download faster and contain less software that could have vulnerabilities, but Alpine uses a different C library (musl), which occasionally causes problems with compiled Python packages. `-slim` is a safe default for Python.

## Working with images

```bash
docker pull python:3.13-slim      # download without running
docker images                     # list local images (also: docker image ls)
docker image inspect python:3.13-slim   # details as JSON
docker rmi python:3.13-slim       # remove an image (also: docker image rm)
docker image prune                # remove unused "dangling" images
```

`docker images` shows repository, tag, image ID, when it was created and its size. An image can't be removed while a container (even a stopped one) uses it; remove the container first.

## Layers in one paragraph

An image is built from **layers**: each layer is a set of file changes stacked on the one below. Images that share a base share those layers on disk and in downloads, which is why pulling a second Python-based image is often quick. When a container runs, Docker adds a thin **writable layer** on top; your changes go there and are lost when the container is removed. Module 3 shows how layers make builds fast.

## Choosing images you can trust

An image is software that runs on your machine and your servers, so treat it like any dependency:

- Prefer **Docker Official Images** (such as `python`, `postgres`, `nginx`) and **Verified Publisher** images from the software's own vendor.
- Check that the image is maintained: recent updates, documentation, a public Dockerfile.
- Avoid random images with a similar name to a popular one; typo-squatting exists.
- Pin versions and update them on purpose.

## Common mistakes

- **Relying on `latest`** in production, then wondering why a rebuild behaves differently.
- **Pulling an image with a typo** in its name from an unknown publisher.
- **Filling the disk** with old images. Check with `docker system df` and clean with `docker image prune`.

## Try it

1. Write the full name Docker uses for `redis:7`.
2. Your build used `node:latest` and started failing after a rebuild, with no code changes. What probably happened, and how do you prevent it?

Possible answers: 1. `docker.io/library/redis:7`. 2. `latest` now points to a newer Node version; pin a version such as `node:22-slim` (or a digest) and upgrade deliberately.

## Summary

- Image names are `registry/namespace/repository:tag`; defaults are Docker Hub and `latest`.
- Pin tags; use a digest for exact repeatability.
- `docker pull`, `images`, `rmi`, `image prune` manage local images.
- Images are made of shared layers; a container adds a writable layer.
- Prefer official and verified images.

## Key terms

- **Registry:** A server that stores and distributes images (Docker Hub, GitHub Container Registry and others).
- **Tag:** A movable version label on an image.
- **Digest:** A content hash that identifies one exact image.
- **Layer:** A set of filesystem changes; images are stacks of layers.
- **Official Image:** An image curated and maintained under Docker Hub's official programme.
