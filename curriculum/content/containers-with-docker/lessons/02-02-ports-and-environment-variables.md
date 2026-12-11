---
title: Ports and environment variables
module: 2
position: 2
minutes: 25
objectives:
  - Publish container ports to the host with -p
  - Explain the difference between host and container ports
  - Configure containers with environment variables and env files
  - Keep secrets out of commands, images and Git
skills: [docker-containers]
sources:
  - title: "Docker documentation: Publishing and exposing ports"
    url: https://docs.docker.com/get-started/docker-concepts/running-containers/publishing-ports/
  - title: "Docker documentation: Overriding container defaults"
    url: https://docs.docker.com/get-started/docker-concepts/running-containers/overriding-container-defaults/
---

## Why this matters

A web server inside a container is useless if nobody can reach it, and an app that only works with hard-coded settings can't move between laptop, test and production. Ports and environment variables are how a container connects to the outside world and how you configure it without rebuilding.

## Publishing ports

Containers have their own network. A program listening on port 80 inside a container isn't reachable from your browser until you **publish** the port:

```bash
docker run -d --name web -p 8080:80 nginx:1.27
```

`-p HOST:CONTAINER` means "connections to port 8080 on my computer go to port 80 in the container". Open http://localhost:8080 and you'll see "Welcome to nginx!".

- The **container port** is fixed by the app (nginx uses 80, PostgreSQL 5432).
- The **host port** is your choice. Two containers can both use port 80 inside, but they need different host ports: `-p 8080:80` and `-p 8081:80`.
- `docker port web` shows the mapping.

By default, `-p 8080:80` listens on **all network interfaces** of the host, so other computers on the network (or the internet, on a server) can reach it. Docker's published ports can bypass simple host firewall rules such as `ufw` on Linux. To keep a service private to your machine, bind to localhost:

```bash
docker run -d -p 127.0.0.1:5432:5432 -e POSTGRES_PASSWORD=dev postgres:17
```

Use this for databases in development: never publish a database to the whole network by accident.

`EXPOSE` in a Dockerfile (module 3) only **documents** which port the app uses; it doesn't publish anything.

## Environment variables

Most images are configured with environment variables. The official PostgreSQL image, for example, refuses to start until you set a password:

```bash
docker run -d --name db \
  -e POSTGRES_PASSWORD=devpassword \
  -e POSTGRES_DB=shop \
  -p 127.0.0.1:5432:5432 \
  postgres:17
```

`-e NAME=value` sets a variable; the image's documentation lists the ones it understands. Your own apps should read settings the same way (in Python, `os.environ["DATABASE_URL"]`), so the same image runs everywhere with different configuration. This follows the widely used "Twelve-Factor App" idea of keeping config in the environment.

For several variables, use an **env file**:

```text
# .env.db  (do not commit real secrets)
POSTGRES_PASSWORD=devpassword
POSTGRES_DB=shop
```

```bash
docker run -d --name db --env-file .env.db postgres:17
```

## Secrets need extra care

Environment variables are convenient but not secret: anyone who can run `docker inspect` on the container can read them, and commands typed with `-e PASSWORD=...` are saved in your shell history.

- Never put real passwords in a Dockerfile or bake them into an image; anyone with the image can extract them.
- Add `.env` files with real secrets to `.gitignore`. Commit an `.env.example` with placeholder values instead.
- In production, use your platform's secret storage (Render, GitHub Actions secrets, Docker/Kubernetes secrets). Lesson 5.1 returns to this.

## Common mistakes

- **"Port is already allocated".** Another container or program uses that host port. Pick another host port or stop the other one.
- **Mixing up the order.** It's `-p HOST:CONTAINER`. `-p 80:8080` for nginx maps to a port nothing listens on.
- **The app inside listens on 127.0.0.1.** Then it only accepts connections from inside the container, and publishing doesn't help. Servers in containers must listen on `0.0.0.0` (for Flask: `flask run --host 0.0.0.0`).
- **Publishing a database to the world.** Bind to `127.0.0.1` or don't publish it at all (containers on the same network can talk without published ports, lesson 4.1).

## Try it

1. Run two nginx containers at the same time, reachable on host ports 8081 and 8082.
2. Run `docker run --rm -e GREETING=Salaam alpine sh -c 'echo $GREETING'`. What's printed? Why the single quotes?

Possible answers: 1. `docker run -d --name a -p 8081:80 nginx:1.27` and `docker run -d --name b -p 8082:80 nginx:1.27`. 2. `Salaam`. Single quotes stop **your** shell from replacing `$GREETING` (with nothing) before Docker sees it; the shell inside the container expands it instead.

## Summary

- `-p HOST:CONTAINER` publishes a port; bind to `127.0.0.1` to keep it private.
- Apps in containers must listen on `0.0.0.0`.
- Configure with `-e` and `--env-file`; images document their variables.
- Environment variables aren't secret storage: keep real secrets out of images and Git.

## Key terms

- **Publishing a port:** Forwarding a host port to a container port.
- **Environment variable:** A named setting passed to a process.
- **Env file:** A file of `NAME=value` lines loaded with `--env-file`.
- **0.0.0.0:** "All interfaces"; the address a server must listen on to be reachable from outside its container.
