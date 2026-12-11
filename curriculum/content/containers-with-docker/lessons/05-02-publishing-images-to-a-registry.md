---
title: Publishing images to a registry
module: 5
position: 2
minutes: 25
objectives:
  - Log in to Docker Hub or GitHub Container Registry safely
  - Tag and push images with a sensible versioning scheme
  - Build images for several processor architectures
  - Decide between public and private images
skills: [container-images]
sources:
  - title: "Docker documentation: docker image push"
    url: https://docs.docker.com/reference/cli/docker/image/push/
  - title: "GitHub Docs: Working with the Container registry"
    url: https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry
  - title: "Docker documentation: Multi-platform builds"
    url: https://docs.docker.com/build/building/multi-platform/
---

## Why this matters

An image on your laptop helps nobody else. To deploy it to a server, share it with your team or run it in CI, you **push** it to a registry. How you tag it decides whether you can tell later exactly what's running and roll back.

## Logging in

**Docker Hub:**

```bash
docker login            # asks for your Docker ID; use an access token rather than your password
```

Create a personal access token in your Docker Hub account settings and use it as the password. Tokens can be limited (read-only, read-write) and revoked.

**GitHub Container Registry (ghcr.io):** create a GitHub personal access token with the `write:packages` scope, then:

```bash
echo "$CR_PAT" | docker login ghcr.io -u YOUR_GITHUB_USERNAME --password-stdin
```

`--password-stdin` keeps the token out of your shell history and the process list. In GitHub Actions you use the built-in `GITHUB_TOKEN` instead (lesson 6.1).

Docker stores credentials in a credential helper or in `~/.docker/config.json`; on shared computers, run `docker logout` when done.

## Tagging and pushing

The image name must include the registry and your namespace:

```bash
docker tag hello-api:1.0 ghcr.io/mati-tech/hello-api:1.0
docker push ghcr.io/mati-tech/hello-api:1.0
```

For Docker Hub it's `docker tag hello-api:1.0 yourname/hello-api:1.0`. Or tag directly while building: `docker build -t ghcr.io/mati-tech/hello-api:1.0 .`.

A good tagging scheme gives the same image several tags:

| Tag | Meaning | Moves? |
| --- | --- | --- |
| `1.4.2` | An exact release (semantic versioning) | Should never move |
| `1.4`, `1` | Latest patch of 1.4 / latest 1.x | Yes |
| `sha-3f2a9c1` | Built from that Git commit | Never |
| `latest` | Newest release, for convenience | Yes |

Deploy using an exact tag or the commit tag (or the digest), never `latest`, so you know what runs and can roll back by deploying the previous tag.

Pushing is fast after the first time: layers the registry already has aren't uploaded again.

## Public or private

- **Public** images can be pulled by anyone. Fine for open-source software; make sure nothing secret is inside.
- **Private** images need login to pull. Use them for company apps. On ghcr.io, a new package is private by default; you change its visibility in the package settings.
- Docker Hub limits how many pulls anonymous and free users can make; logged-in, paid or mirrored pulls get higher limits. CI systems that pull a lot should log in or use a mirror.

## Multi-platform images

Servers are usually `linux/amd64` (x86), but Apple silicon Macs and many cloud servers are `linux/arm64`. An image built on an M-series Mac is arm64 by default and may not run on an x86 server (`exec format error`). Build both into one image with Buildx:

```bash
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t ghcr.io/mati-tech/hello-api:1.0 \
  --push .
```

The registry stores one **manifest list**; each machine pulls the version for its architecture automatically. Building for a foreign architecture uses emulation and is slower. Docker Desktop supports this out of the box; on Linux you may need to set up QEMU emulation or a builder with the `docker-container` driver first, as the multi-platform documentation explains.

## Common mistakes

- **`denied: requested access to the resource is denied`.** Not logged in, wrong namespace in the tag, or a token without write permission.
- **Pushing `latest` only.** You lose the ability to tell versions apart and roll back.
- **Reusing a version tag** for a different build. Treat `1.4.2` as immutable.
- **Building on an ARM Mac and deploying to x86** without `--platform`.

## Try it

1. You've built `shop-api:dev`. Write the commands to publish it as version 2.0.0 and as the commit `9b1c2d4` on ghcr.io under the user `mati-tech`.
2. A teammate's server shows `exec format error` when starting your image. What likely happened?

Possible answers: 1. `docker tag shop-api:dev ghcr.io/mati-tech/shop-api:2.0.0`, `docker tag shop-api:dev ghcr.io/mati-tech/shop-api:sha-9b1c2d4`, then `docker push` both (or `docker push --all-tags ghcr.io/mati-tech/shop-api`). 2. The image was built for another architecture (for example arm64 on a Mac) and the server is amd64; build with `--platform linux/amd64,linux/arm64`.

## Summary

- Log in with access tokens and `--password-stdin`; log out on shared machines.
- Tag with registry and namespace; publish exact version and commit tags; deploy those, not `latest`.
- Choose public or private deliberately.
- `docker buildx build --platform ... --push` publishes multi-architecture images.

## Key terms

- **Push:** Upload an image to a registry.
- **Access token:** A revocable credential used instead of a password.
- **Semantic versioning:** `MAJOR.MINOR.PATCH` version numbers.
- **Manifest list:** A registry entry pointing to images for several platforms.
