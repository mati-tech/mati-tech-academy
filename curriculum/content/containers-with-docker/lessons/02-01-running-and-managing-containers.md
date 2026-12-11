---
title: Running and managing containers
module: 2
position: 1
minutes: 25
objectives:
  - Run containers in the background with names
  - Follow logs and run commands in running containers
  - Stop, start, restart and remove containers
  - Set restart policies and resource limits
skills: [docker-containers]
sources:
  - title: "Docker documentation: docker container run"
    url: https://docs.docker.com/reference/cli/docker/container/run/
  - title: "Docker documentation: Start containers automatically"
    url: https://docs.docker.com/engine/containers/start-containers-automatically/
---

## Why this matters

Real services run for days, not seconds. You need to start them in the background, look at what they're doing, get inside when something's wrong, and stop them cleanly. These commands are the daily toolkit.

## Running in the background

```bash
docker run -d --name web nginx:1.27
```

- `-d` (detached) runs the container in the background and prints its full ID.
- `--name web` gives it a name, so you don't have to copy IDs. Names must be unique; a second `--name web` fails until the first container is removed.

`docker ps` now shows it running. Nginx is listening on port 80 **inside** the container; lesson 2.2 shows how to reach it from your browser.

## Seeing what it does

```bash
docker logs web          # everything the container printed
docker logs -f web       # follow new output (Ctrl+C to stop following)
docker logs --tail 20 web
```

Docker collects whatever the main process writes to standard output and standard error. That's why containerised apps should **log to stdout/stderr**, not to files inside the container.

```bash
docker exec -it web sh                # open a shell inside the running container
docker exec web cat /etc/nginx/nginx.conf   # run one command
docker inspect web                    # full configuration and state as JSON
docker stats                          # live CPU and memory use (Ctrl+C to exit)
```

`exec` runs an **extra** process in an existing container; when you exit the shell, the container keeps running. Some minimal images don't contain `sh` or `bash` at all; lesson 5.3 covers what to do then.

## The life cycle

```bash
docker stop web      # ask the main process to stop (SIGTERM), force-kill after 10 s
docker start web     # start the same stopped container again
docker restart web
docker rm web        # remove a stopped container
docker rm -f web     # stop and remove in one step
```

A container lives as long as its **main process** (the command it started with). If that process exits, the container stops. This is why a container running `echo hi` stops immediately, while nginx keeps running.

A stopped container still has its writable layer; `docker start` brings it back with its files. `docker rm` deletes it for good.

## Restart policies

```bash
docker run -d --name web --restart unless-stopped nginx:1.27
```

| Policy | Behaviour |
| --- | --- |
| `no` (default) | Never restart automatically |
| `on-failure[:N]` | Restart if it exits with an error, optionally at most N times |
| `always` | Always restart; also start when the Docker daemon starts |
| `unless-stopped` | Like `always`, except after you stopped it yourself |

Restart policies keep a single-machine service running after crashes and reboots. For many machines, you'll use an orchestrator (lesson 6.2).

## Resource limits

```bash
docker run -d --name worker --memory 256m --cpus 0.5 python:3.13-slim sleep 3600
```

Without limits, one container can use all the host's memory. With `--memory`, a container that goes over its limit is killed by the kernel (you'll see exit code 137 in `docker ps -a`, "OOMKilled" in `docker inspect`).

## Common mistakes

- **"My container exits immediately."** Its main process finished (or crashed). Check `docker logs NAME` and `docker ps -a` for the exit code.
- **Name already in use.** Remove the old container or pick another name.
- **Editing files inside a running container to fix a bug.** The fix disappears when the container is replaced. Change the image instead.
- **Logging to files inside the container.** `docker logs` won't show them, and they fill the writable layer.

## Try it

1. Start `nginx:1.27` in the background named `site` with the restart policy `unless-stopped`.
2. Show its last 5 log lines, then open a shell inside and list `/usr/share/nginx/html`.
3. Remove it in one command.

Possible answers: 1. `docker run -d --name site --restart unless-stopped nginx:1.27` 2. `docker logs --tail 5 site`, then `docker exec -it site sh` and `ls /usr/share/nginx/html` (you'll see `index.html` and `50x.html`). 3. `docker rm -f site`.

## Summary

- `-d` runs in the background, `--name` gives a usable name.
- `logs -f`, `exec -it`, `inspect` and `stats` show what's happening.
- A container runs as long as its main process; `stop`, `start`, `restart`, `rm` manage it.
- Restart policies and `--memory`/`--cpus` make single-host services more robust.

## Key terms

- **Detached mode:** Running a container in the background (`-d`).
- **Main process:** The command a container starts with; the container stops when it exits.
- **Restart policy:** Rule for when Docker restarts a container automatically.
- **Exit code 137:** The process was killed (often for using too much memory).
