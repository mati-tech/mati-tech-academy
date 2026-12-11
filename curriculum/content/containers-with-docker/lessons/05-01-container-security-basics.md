---
title: Container security basics
module: 5
position: 1
minutes: 30
objectives:
  - Run containers as a non-root user
  - Keep secrets out of images and handle them safely at run time
  - Scan images for known vulnerabilities and keep them updated
  - Reduce what a container is allowed to do
skills: [container-security]
sources:
  - title: "Docker documentation: Building best practices"
    url: https://docs.docker.com/build/building/best-practices/
  - title: "Docker documentation: Docker Engine security"
    url: https://docs.docker.com/engine/security/
  - title: "OWASP Docker Security Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html
---

## Why this matters

Containers isolate apps, but they share the host's kernel, and images are full of third-party software. A vulnerable library, a leaked password in an image, or a container running as root with too many permissions can turn one bug into a compromised server. A few habits remove most of the risk.

## 1. Don't run as root

By default, processes in a container run as `root`. If an attacker breaks into your app, they're root inside the container, which makes escaping to the host and damaging mounted files much easier. Create a normal user in the Dockerfile:

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home --uid 10001 appuser
USER appuser
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

Everything after `USER` (including the running app) uses `appuser`. Ports below 1024 need extra privileges, which is one reason apps listen on ports like 8000 or 8080 inside containers. If the app must write files, give that user ownership of the folder (for example `COPY --chown=appuser:appuser . .`). Check with `docker exec CONTAINER whoami`.

## 2. Keep secrets out of images

Anything in an image can be read by anyone who has the image, even if a later layer deletes it (`docker history`, or simply extracting the layers).

- Never `COPY` a `.env` file, keys or certificates into an image; list them in `.dockerignore`.
- Never put secrets in `ENV` or `ARG` in the Dockerfile.
- If a **build** needs a secret (for example a token for a private package index), use BuildKit secret mounts, which aren't stored in layers:

```dockerfile
RUN --mount=type=secret,id=pip_token \
    PIP_INDEX_URL="https://user:$(cat /run/secrets/pip_token)@pypi.example.com/simple" \
    pip install --no-cache-dir -r requirements.txt
```

```bash
docker build --secret id=pip_token,src=./pip_token.txt .
```

- At **run time**, pass secrets from your platform's secret store as environment variables or files. Docker Compose and orchestrators support mounting secrets as files under `/run/secrets/`, which don't show up in `docker inspect`.

## 3. Know what's in your images

Base images and dependencies get security fixes all the time. Scan images for known vulnerabilities (CVEs):

```bash
docker scout quickview hello-api:1.0     # Docker's own scanner (needs a Docker account)
docker scout cves hello-api:1.0
trivy image hello-api:1.0                # popular open-source scanner
```

Then act on the results: rebuild regularly so you get the updated base image (`docker build --pull` checks for a newer base), update dependencies, and prefer slim bases so there's less to patch. Not every finding is exploitable in your app, but critical ones with a fix available should be fixed.

## 4. Give containers fewer powers

Useful `docker run` (and Compose) options:

| Option | Effect |
| --- | --- |
| `--read-only` | The container's filesystem is read-only; add `--tmpfs /tmp` if the app needs scratch space |
| `--cap-drop ALL` | Removes Linux capabilities (special root powers); add back only what's needed with `--cap-add` |
| `--security-opt no-new-privileges` | Stops processes gaining more privileges (for example via setuid programs) |
| `--memory`, `--cpus`, `--pids-limit` | Limits resources so one container can't starve the host |

Never use these without a very good reason:

- `--privileged`: gives the container almost full access to the host.
- Mounting the Docker socket (`-v /var/run/docker.sock:/var/run/docker.sock`): whoever controls that container controls Docker, which means root on the host.

Also remember the host side: keep Docker and the host OS updated, and only give trusted people access to the Docker daemon (the `docker` group is root-equivalent).

## Common mistakes

- **Running as root** because it's the default.
- **"I deleted the secret in the next RUN."** It's still in the earlier layer.
- **Scanning once and never rebuilding.** New vulnerabilities are found in old images every week.
- **`--privileged` to "fix" a permissions error.** Find the specific permission instead.

## Try it

1. Review this Dockerfile and list the security problems:

```dockerfile
FROM python:latest
COPY . /app
ENV DB_PASSWORD=SuperSecret123
RUN pip install -r /app/requirements.txt
CMD python /app/app.py
```

Possible answer: unpinned and large base (`latest`, full image); `COPY .` without a `.dockerignore` can include `.env` and `.git`; a password in `ENV` is baked into the image; runs as root (no `USER`); shell-form `CMD` (signals); also no `WORKDIR` and a cache-unfriendly order. Fixes: `python:3.13-slim`, `.dockerignore`, password passed at run time, a non-root `USER`, exec-form `CMD`.

## Summary

- Add a non-root `USER`; keep apps on unprivileged ports.
- Secrets never go into images: use `.dockerignore`, BuildKit secret mounts for builds and the platform's secret store at run time.
- Scan images, rebuild regularly with `--pull`, keep bases slim.
- Drop capabilities, consider read-only filesystems, set limits; avoid `--privileged` and the Docker socket.

## Key terms

- **Non-root user:** An ordinary user account the app runs as inside the container.
- **CVE:** A publicly listed known vulnerability.
- **Image scanning:** Checking an image's packages against vulnerability databases.
- **Linux capability:** One piece of root's special permissions, which can be granted or removed separately.
- **Privileged container:** A container with almost full access to the host; avoid.
