---
title: Your first Dockerfile
module: 3
position: 1
minutes: 30
objectives:
  - Write a Dockerfile for a small Python web app
  - Explain FROM, WORKDIR, COPY, RUN, ENV, EXPOSE and CMD
  - Build and tag an image and run it
  - Choose between exec form and shell form for CMD
skills: [container-images]
sources:
  - title: "Dockerfile reference"
    url: https://docs.docker.com/reference/dockerfile/
  - title: "Docker documentation: Writing a Dockerfile"
    url: https://docs.docker.com/get-started/docker-concepts/building-images/writing-a-dockerfile/
---

## Why this matters

So far you've run other people's images. A **Dockerfile** is how you package **your own** app: a plain text recipe that anyone (or any CI server) can turn into the same image. It also documents exactly what your app needs to run.

## The app

A tiny Flask app in a folder called `hello-api`:

```python
# app.py
import os
from flask import Flask

app = Flask(__name__)

@app.get("/")
def index():
    return {"message": "Hello from a container", "env": os.environ.get("APP_ENV", "dev")}
```

```text
# requirements.txt
flask==3.1.0
gunicorn==23.0.0
```

Flask turns the returned dictionary into JSON. **Gunicorn** is a production web server for Python apps; Flask's built-in server is for development only.

## The Dockerfile

Create a file named exactly `Dockerfile` (no extension) next to `app.py`:

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV APP_ENV=production
EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

Line by line:

| Instruction | Meaning |
| --- | --- |
| `FROM python:3.13-slim` | Start from the official slim Python image (pinned version). |
| `WORKDIR /app` | Create `/app` if needed and use it as the current folder for the next instructions and at run time. Use absolute paths. |
| `COPY requirements.txt .` | Copy a file from your folder (the **build context**) into the image's current folder. |
| `RUN pip install ...` | Run a command **while building**; its result is saved in the image. `--no-cache-dir` keeps pip's download cache out of the image. |
| `COPY . .` | Copy the rest of the project. |
| `ENV APP_ENV=production` | Set a default environment variable (can be overridden with `-e`). |
| `EXPOSE 8000` | Document the port the app listens on. |
| `CMD [...]` | The default command when a container **starts**. |

Why copy `requirements.txt` first and the code later? Because of the build cache: lesson 3.2 explains it. It's a habit worth having from day one.

## Build and run

```bash
docker build -t hello-api:1.0 .
docker run -d --name hello -p 8000:8000 hello-api:1.0
curl http://localhost:8000/
```

- `-t hello-api:1.0` tags the image with a name and version.
- The final `.` is the **build context**: the folder whose files `COPY` can use.

The response is:

```json
{"env":"production","message":"Hello from a container"}
```

Override the variable: `docker run --rm -p 8001:8000 -e APP_ENV=staging hello-api:1.0`.

## RUN vs CMD, and the two forms

- `RUN` runs at **build time**, once. `CMD` runs at **container start**, every time.
- Only the last `CMD` in a Dockerfile counts. Anything after the image name in `docker run` replaces it: `docker run --rm -it hello-api:1.0 python` gives you a Python prompt instead.
- `ENTRYPOINT` sets a command that `docker run` arguments are **appended** to, rather than replacing. Use it for images that behave like a single program; `CMD` is enough for most apps.

**Exec form** `CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]` runs the program directly. **Shell form** `CMD gunicorn --bind 0.0.0.0:8000 app:app` runs it through `/bin/sh -c`. Prefer exec form: with shell form, the shell is the main process and may not pass on the stop signal, so `docker stop` waits 10 seconds and then kills your app instead of letting it shut down cleanly.

## Common mistakes

- **Using `localhost`/`127.0.0.1` as the bind address.** The app must listen on `0.0.0.0`.
- **`COPY ../something`.** You can only copy files inside the build context.
- **`RUN cd /app`.** Each `RUN` starts fresh; use `WORKDIR` instead.
- **Forgetting to rebuild.** Changing `app.py` doesn't change an existing image; run `docker build` again.
- **Unpinned dependencies.** `flask` without a version can install something different next month.

## Try it

1. Add a route `/health` that returns `{"status": "ok"}`, rebuild as `hello-api:1.1` and test it.
2. What's printed by `docker run --rm hello-api:1.1 python -c "print(2 + 2)"`, and why doesn't Gunicorn start?

Possible answers: 1. Add `@app.get("/health")` with `def health(): return {"status": "ok"}`, then `docker build -t hello-api:1.1 .` and `curl localhost:8000/health` after running it. 2. `4`. The command after the image name replaces `CMD`.

## Summary

- A Dockerfile is a recipe: `FROM` a base, set `WORKDIR`, `COPY` files, `RUN` build steps, set `ENV`/`EXPOSE`, and define `CMD`.
- `docker build -t name:tag .` builds from the current folder (the build context).
- `RUN` is build time; `CMD` is start time and can be overridden.
- Prefer exec form for `CMD`.

## Key terms

- **Dockerfile:** A text file of instructions for building an image.
- **Build context:** The files sent to the builder; `COPY` can only use these.
- **Base image:** The image named in `FROM`.
- **Exec form:** The JSON-array form of `CMD`/`ENTRYPOINT`, which runs the program without a shell.
- **ENTRYPOINT:** A fixed command that run arguments are appended to.
