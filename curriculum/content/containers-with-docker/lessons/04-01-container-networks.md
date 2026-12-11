---
title: Container networks
module: 4
position: 1
minutes: 25
objectives:
  - Create a user-defined bridge network
  - Connect containers that find each other by name
  - Explain why databases don't need published ports
  - Reach a service on the host from a container
skills: [docker-containers]
sources:
  - title: "Docker documentation: Networking overview"
    url: https://docs.docker.com/engine/network/
  - title: "Docker documentation: Bridge network driver"
    url: https://docs.docker.com/engine/network/drivers/bridge/
---

## Why this matters

Real apps are several containers: a web app, a database, maybe a cache. They need to talk to each other safely, without exposing the database to the outside world. Docker networks make that easy, once you know one important detail.

## The default network and a user-defined one

Containers started without `--network` join the **default bridge network**. There, containers can only reach each other by IP address, which changes every time. Don't rely on it.

Create your own **user-defined bridge network** instead:

```bash
docker network create shopnet

docker run -d --name db --network shopnet \
  -e POSTGRES_PASSWORD=dev \
  -v pgdata:/var/lib/postgresql/data \
  postgres:17

docker run -d --name api --network shopnet -p 8000:8000 \
  -e DATABASE_URL=postgresql://postgres:dev@db:5432/postgres \
  shop-api:1.0
```

On a user-defined network, Docker provides **DNS by container name**: the `api` container connects to the host name `db`, and Docker resolves it to the database container's current address. Notice the connection string uses `db:5432`, not `localhost`.

Test it from a throwaway container:

```bash
docker run --rm --network shopnet postgres:17 pg_isready -h db -U postgres
# db:5432 - accepting connections
```

## Published vs internal ports

The database above has **no `-p`**. Containers on `shopnet` can reach port 5432 on `db`; your laptop and the internet can't. Only the API's port 8000 is published. This is the safe default:

- Publish only what users must reach (the web app or a reverse proxy).
- Keep databases, caches and internal services on private networks.

Remember: inside a container, `localhost` means **that container**. An API that connects to `localhost:5432` looks for a database inside its own container and fails with "connection refused".

## Useful commands

```bash
docker network ls
docker network inspect shopnet       # which containers are connected, and their addresses
docker network connect shopnet other  # attach a running container
docker network disconnect shopnet other
docker network rm shopnet
```

A container can be on several networks. That's how you separate tiers: for example, a `frontend` network with the proxy and API, and a `backend` network with the API and database, so the proxy can't reach the database at all.

## Reaching the host

Sometimes a container needs a service running directly on your computer (say, a database you installed normally). On Docker Desktop, use the special name `host.docker.internal`. On Linux, add it yourself:

```bash
docker run --rm --add-host=host.docker.internal:host-gateway alpine ping -c 1 host.docker.internal
```

There is also `--network host`, which makes the container share the host's network directly (no isolation, no port mapping). It's mainly useful on Linux for special cases; avoid it as a default.

## Common mistakes

- **Using `localhost`** to reach another container. Use its name.
- **Using the default bridge network** and wondering why names don't resolve.
- **Publishing database ports** "just in case".
- **Containers on different networks** can't see each other; check `docker network inspect`.

## Try it

1. A Flask container on network `appnet` must connect to Redis running in a container named `cache` on the same network, port 6379. What host and port go in its settings?
2. Run `docker run --rm --network shopnet alpine nslookup db` (with the `db` container from above running). What do you learn?

Possible answers: 1. Host `cache`, port `6379` (for example `redis://cache:6379/0`). No published port needed. 2. The name `db` resolves to the database container's IP address via Docker's built-in DNS.

## Summary

- Use user-defined bridge networks; containers on them find each other by name.
- Inside a container, `localhost` is the container itself.
- Publish only public-facing ports; keep databases internal.
- `host.docker.internal` reaches the host (add it with `host-gateway` on Linux).

## Key terms

- **Bridge network:** A private virtual network on one host for containers.
- **User-defined network:** A bridge network you create; provides DNS by container name.
- **Service discovery:** Finding another service by name instead of address.
- **host.docker.internal:** A name for the host machine from inside a container.
