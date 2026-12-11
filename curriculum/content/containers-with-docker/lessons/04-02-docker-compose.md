---
title: Docker Compose
module: 4
position: 2
minutes: 30
objectives:
  - Describe a multi-container app in a compose.yaml file
  - Start, inspect and stop the app with docker compose
  - Use service names, volumes and environment settings in Compose
  - Wait for a healthy database with healthchecks and depends_on
skills: [docker-compose]
sources:
  - title: "Docker documentation: Docker Compose"
    url: https://docs.docker.com/compose/
  - title: "Compose file reference"
    url: https://docs.docker.com/reference/compose-file/
  - title: "Docker documentation: Control startup order"
    url: https://docs.docker.com/compose/how-tos/startup-order/
---

## Why this matters

The last lesson needed a network command, two long `docker run` commands and a volume, typed in the right order. Nobody wants to remember that, and new teammates will get it wrong. **Docker Compose** describes the whole app in one file and starts it with one command.

## A compose.yaml

In your project folder, create `compose.yaml` (the preferred name; `docker-compose.yml` also works):

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:dev@db:5432/shop
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: dev
      POSTGRES_DB: shop
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 3s
      retries: 10

volumes:
  pgdata:
```

- `services` lists the containers. Each **service name** (`api`, `db`) is also its host name on the network.
- `build: .` builds the image from the Dockerfile in this folder; `image:` uses an existing image.
- `ports`, `environment` and `volumes` are the same ideas as `-p`, `-e` and `-v`. Quote port mappings (YAML can misread some unquoted `xx:yy` values as numbers).
- The top-level `volumes:` declares named volumes.
- Compose automatically creates a **network** for the project, so services find each other by name. No `docker network create` needed.

You may see old files starting with `version: "3.8"`. That key is obsolete; current Compose ignores it and warns, so leave it out.

## Starting order and healthchecks

`depends_on` alone only makes Compose **start** `db` before `api`. It doesn't wait until PostgreSQL is ready to accept connections, which takes a few seconds. With `condition: service_healthy`, Compose waits until the `db` healthcheck passes. `pg_isready` is a small tool included in the postgres image that reports whether the server accepts connections.

Your app should still retry its database connection on start-up: databases restart in production too.

## Everyday commands

```bash
docker compose up -d          # build if needed, create network/volumes, start everything
docker compose ps             # status of the services
docker compose logs -f api    # follow one service's logs
docker compose exec db psql -U postgres shop   # run a command in a service
docker compose up -d --build  # rebuild images after code changes
docker compose stop           # stop, keep containers
docker compose down           # stop and remove containers and network (volumes kept)
docker compose down -v        # ...and delete the named volumes: data is gone
```

Note the command is `docker compose` (with a space), Compose version 2, built into Docker. The old separate `docker-compose` program is no longer maintained.

Compose names things after the **project**, by default the folder name: containers like `shop-api-1`, the volume `shop_pgdata`.

## Common mistakes

- **Using `localhost` in `DATABASE_URL`.** Use the service name.
- **Expecting `depends_on` to wait for readiness** without a healthcheck condition.
- **Running `down -v` without meaning to delete data.**
- **Forgetting `--build`** after changing code, then testing the old image.
- **Indentation errors.** YAML uses spaces, never tabs; `docker compose config` checks and prints the final configuration.

## Try it

1. Add a `cache` service using `redis:7` to the file above and give `api` an environment variable for it.
2. You change `app.py`. Which command makes the running app use the change?

Possible answers: 1. Add under `services`: `cache:` with `image: redis:7`, and in `api.environment` add `REDIS_URL: redis://cache:6379/0`. 2. `docker compose up -d --build` (rebuilds the `api` image and recreates only containers that changed).

## Summary

- `compose.yaml` describes services, networks and volumes; service names are host names.
- `docker compose up -d`, `ps`, `logs`, `exec`, `down` manage the whole app.
- Use healthchecks with `depends_on: condition: service_healthy` to wait for readiness.
- `down` keeps volumes; `down -v` deletes them.

## Key terms

- **Docker Compose:** A tool for defining and running multi-container apps from a YAML file.
- **Service:** One container definition in Compose (can run several replicas).
- **Healthcheck:** A command Docker runs regularly to see whether a container is healthy.
- **Project:** The group of resources Compose creates, named after the folder by default.
