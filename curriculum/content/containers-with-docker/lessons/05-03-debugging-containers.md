---
title: Debugging containers
module: 5
position: 3
minutes: 30
objectives:
  - Follow a step-by-step routine for a container that won't start or misbehaves
  - Read exit codes and container state
  - Get inside images without a shell or with a broken start command
  - Diagnose network problems between containers
skills: [docker-containers]
sources:
  - title: "Docker documentation: docker container inspect"
    url: https://docs.docker.com/reference/cli/docker/container/inspect/
  - title: "Docker documentation: docker container run (exit status)"
    url: https://docs.docker.com/reference/cli/docker/container/run/
  - title: "Docker documentation: docker container cp"
    url: https://docs.docker.com/reference/cli/docker/container/cp/
---

## Why this matters

"The container keeps restarting" and "the app can't reach the database" are the two most common Docker problems. Guessing wastes hours. A fixed routine finds most causes in minutes.

## The routine

1. **What state is it in?** `docker ps -a` (or `docker compose ps -a`). Is it running, restarting, exited? With which exit code?
2. **What did it say?** `docker logs NAME` (add `--tail 50`). Most answers are here: a stack trace, "address already in use", "password authentication failed".
3. **How is it configured?** `docker inspect NAME`: environment variables, mounts, networks, command, health status.
4. **Look inside.** `docker exec -it NAME sh` if it runs; otherwise start a debugging container (below).
5. **Change one thing at a time**, then re-test.

## Exit codes

| Code | Usually means |
| --- | --- |
| 0 | The main process finished normally (maybe it wasn't meant to finish: a script instead of a server) |
| 1 | The app crashed with an error: read the logs |
| 125 | `docker run` itself failed (bad option, name in use) |
| 126 | The command exists but can't be executed (permissions, not executable) |
| 127 | Command not found (typo in `CMD`, program not installed, wrong `PATH`) |
| 137 | Killed with SIGKILL: often out of memory, or it didn't stop within the timeout |
| 143 | Stopped with SIGTERM (a normal `docker stop`) |

Quick checks:

```bash
docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}}' api
docker inspect --format '{{json .State.Health}}' db
```

## When you can't get a shell

**The container exits immediately.** Start the same image with a shell instead of its normal command:

```bash
docker run --rm -it --entrypoint sh shop-api:1.0
```

Now you can check whether files are where you expect (`ls /app`), whether the program exists (`which gunicorn`), and run the start command by hand to see the error.

**The image has no shell** (distroless or scratch images). Options:

- Copy files out and look at them on your computer: `docker cp api:/app/config.yaml .`
- Attach a debugging container to the same network and process space, for example a tools image like `busybox`:

```bash
docker run --rm -it --network container:api --pid container:api busybox sh
```

`--network container:api` shares the API container's network, so `localhost` here is the API's localhost.

Docker Desktop also offers the `docker debug` command for this purpose; check the documentation for your edition.

## Network problems

From inside the calling container (or a debug container on the same network):

```bash
docker exec -it api sh
getent hosts db          # does the name resolve?
nc -zv db 5432           # is the port reachable? (if nc is installed)
```

Typical causes:

- **Name doesn't resolve:** containers on different networks, or on the default bridge network.
- **Connection refused:** the target isn't listening yet (use healthchecks), listens on `127.0.0.1` inside its container, or you used `localhost` instead of the service name.
- **Works from inside, not from the browser:** missing or wrong `-p`, or the port is bound to `127.0.0.1` on a remote server.

## Other useful tools

- `docker compose config`: the final configuration after variables and overrides.
- `docker events`: a live stream of what Docker is doing (starts, dies, health changes).
- `docker stats`: is something using all the memory or CPU?
- `docker system df`: is the disk full of images, build cache and volumes? Clean with `docker system prune` (it removes stopped containers, unused networks, dangling images and build cache; it keeps volumes unless you add `--volumes`).

## Common mistakes

- **Restarting again and again** instead of reading the logs.
- **Changing several things at once**, so you don't know what fixed it.
- **Debugging in the container and forgetting to fix the image.** Apply the fix to the Dockerfile or configuration.
- **`docker system prune -a --volumes` in panic** and losing data.

## Try it

For each symptom, give the most likely cause and the next command:

1. `docker ps -a` shows `Exited (127)` for a new image.
2. The API logs `could not connect to server: Connection refused ... localhost:5432`.
3. A worker container shows `Exited (137)` after processing a large file.

Possible answers: 1. Command not found in `CMD`; run `docker run --rm -it --entrypoint sh IMAGE` and check the program and `PATH`. 2. The API uses `localhost` instead of the database's service name; fix `DATABASE_URL` to use `db`, check with `docker inspect` that the variable is right. 3. Probably out of memory; check `docker inspect --format '{{.State.OOMKilled}}'` and raise the memory limit or process the file in pieces.

## Summary

- Routine: state (`ps -a`), logs, configuration (`inspect`), look inside, change one thing.
- Exit codes point to the cause: 127 not found, 137 killed (often memory), 1 app error.
- Override the entrypoint, copy files out, or attach a debug container to the same network.
- Most network problems are wrong names, wrong networks, `localhost`, or a service that isn't ready.

## Key terms

- **Exit code:** The number a process returns when it ends; 0 means success.
- **OOMKilled:** The kernel killed the process for exceeding its memory limit.
- **Entrypoint override:** Starting an image with a different first command (`--entrypoint`).
- **Debug container:** A temporary container with tools, attached to another container's network or processes.
