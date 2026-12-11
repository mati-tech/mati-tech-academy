---
title: "Layers, caching and .dockerignore"
module: 3
position: 2
minutes: 25
objectives:
  - Explain how each instruction creates a layer and how the build cache works
  - Order Dockerfile instructions for fast rebuilds
  - Write a .dockerignore file
  - Combine package installation and clean-up in one RUN
skills: [container-images]
sources:
  - title: "Docker documentation: Building best practices"
    url: https://docs.docker.com/build/building/best-practices/
  - title: "Docker documentation: Docker build cache"
    url: https://docs.docker.com/build/cache/
  - title: "Docker documentation: Build context and .dockerignore"
    url: https://docs.docker.com/build/concepts/context/
---

## Why this matters

A badly ordered Dockerfile reinstalls every dependency each time you change one line of code: minutes per build, many times a day, on every developer's machine and in CI. A well ordered one rebuilds in seconds. A missing `.dockerignore` can also leak secrets into images.

## Layers and the cache

Instructions that change files (`RUN`, `COPY`, `ADD`) each create a **layer**. When you rebuild, Docker checks each instruction in order:

- If the instruction and its inputs are unchanged (for `COPY`, the copied files' contents), Docker **reuses the cached layer**.
- As soon as one instruction changes, that layer **and every layer after it** are rebuilt.

Look at the build output: reused steps are marked `CACHED`.

## Order for fast rebuilds

Compare two Dockerfiles for the same app:

```dockerfile
# Slow: any code change reinstalls all packages
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

```dockerfile
# Fast: packages are reinstalled only when requirements.txt changes
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

The rule: **put things that change rarely first, and things that change often last.** Dependencies change less often than code. The same pattern works for other languages: copy `package.json` and `package-lock.json`, run `npm ci`, then copy the source.

## .dockerignore

`docker build .` sends the whole build context to the builder. A `.dockerignore` file next to the Dockerfile excludes files, using patterns like `.gitignore`:

```text
.git
.venv
__pycache__/
*.pyc
.env
*.log
node_modules
Dockerfile
.dockerignore
```

This matters for three reasons:

1. **Security:** without it, `COPY . .` copies your `.env` with real passwords and your `.git` history into the image.
2. **Speed:** a large `.venv` or `node_modules` makes every build slower.
3. **Cache:** changes to ignored files (like logs) no longer invalidate the `COPY . .` layer.

## Installing system packages

When you need operating system packages, do the update, install and clean-up in **one** `RUN`:

```dockerfile
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/*
```

- Separate `RUN apt-get update` and `RUN apt-get install` lines can break: the cached update layer gets old while the install line changes, and you install outdated or missing packages.
- `--no-install-recommends` avoids installing extra packages you didn't ask for.
- Deleting the package lists in the **same** `RUN` keeps them out of the layer. Deleting files in a later `RUN` doesn't shrink the image: the earlier layer still contains them.

## Seeing the layers

```bash
docker history hello-api:1.0     # each layer, its size and the instruction that made it
docker image ls hello-api        # total size
```

## Common mistakes

- **`COPY . .` before installing dependencies.** Slow rebuilds.
- **No `.dockerignore`.** Secrets and junk in the image.
- **Removing files in a later `RUN`** and expecting a smaller image.
- **Expecting the cache to notice remote changes.** `RUN pip install requests` stays cached even if a new version is released; pin versions and rebuild with `docker build --no-cache` when you need a fresh install.

## Try it

1. A Dockerfile has: `FROM`, `WORKDIR`, `COPY . .`, `RUN pip install -r requirements.txt`, `CMD`. You change `app.py`. Which steps rebuild? Rewrite it to be faster.
2. Write a `.dockerignore` for a Python project with a `.venv`, a `.env` and a `tests/` folder you don't want in the image.

Possible answers: 1. `COPY . .` and the `pip install` rebuild (and everything after). Copy `requirements.txt`, install, then `COPY . .`. 2. Lines `.venv`, `.env`, `tests/`, plus `.git` and `__pycache__/`.

## Summary

- Each `RUN`/`COPY`/`ADD` makes a layer; a change rebuilds that layer and all later ones.
- Order instructions from rarely changing to often changing; install dependencies before copying code.
- `.dockerignore` keeps secrets, junk and cache-busting files out of the build.
- Update, install and clean up OS packages in a single `RUN`.

## Key terms

- **Build cache:** Stored layers that Docker reuses when nothing they depend on changed.
- **Cache invalidation:** A change that forces a layer and all later layers to rebuild.
- **.dockerignore:** A file listing paths to exclude from the build context.
