---
title: Compose for real projects
module: 4
position: 3
minutes: 30
objectives:
  - Keep secrets and settings out of compose.yaml with .env and variable interpolation
  - Use an override file for development-only settings
  - Reload code automatically during development
  - Use profiles for optional services
skills: [docker-compose]
sources:
  - title: "Docker documentation: Set environment variables in Compose"
    url: https://docs.docker.com/compose/how-tos/environment-variables/
  - title: "Docker documentation: Merge Compose files"
    url: https://docs.docker.com/compose/how-tos/multiple-compose-files/merge/
  - title: "Docker documentation: Use Compose Watch"
    url: https://docs.docker.com/compose/how-tos/file-watch/
  - title: "Docker documentation: Using profiles with Compose"
    url: https://docs.docker.com/compose/how-tos/profiles/
---

## Why this matters

The Compose file from the last lesson has the password `dev` written into it, and you must rebuild after every code change. A real project needs settings that differ per developer and environment, secrets kept out of Git, fast feedback while coding, and optional tools. Compose has a feature for each.

## Variables and .env

Compose replaces `${NAME}` in `compose.yaml` with values from your shell or from a file named `.env` in the project folder:

```yaml
services:
  db:
    image: postgres:${POSTGRES_VERSION:-17}
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?set POSTGRES_PASSWORD in .env}
      POSTGRES_DB: shop
```

```text
# .env  (in .gitignore)
POSTGRES_PASSWORD=change-me-locally
```

- `${NAME:-default}` uses a default if the variable is missing or empty.
- `${NAME:?message}` stops with an error message if it's missing: much better than starting with an empty password.
- Commit a `.env.example` showing which variables are needed.
- `docker compose config` shows the file with all values filled in (including secrets, so don't paste its output publicly).

To pass a whole file of variables **into a container** (rather than into the Compose file), use `env_file:`:

```yaml
  api:
    env_file: .env.api
```

## Development overrides

If a file named `compose.override.yaml` exists next to `compose.yaml`, Compose **merges** it in automatically. Put development-only settings there:

```yaml
# compose.override.yaml
services:
  api:
    command: ["flask", "--app", "app", "run", "--host", "0.0.0.0", "--port", "8000", "--debug"]
    volumes:
      - ./:/app
  db:
    ports:
      - "127.0.0.1:5432:5432"
```

Here the code folder is bind-mounted into the container and Flask's debug server reloads on every save: no rebuilds while coding. The database is reachable from your laptop's tools, but only on localhost.

In production you don't use the override. Name files explicitly instead:

```bash
docker compose -f compose.yaml -f compose.prod.yaml up -d
```

## Compose Watch

An alternative to bind mounts is **Compose Watch**, which syncs changed files into the container or rebuilds when needed:

```yaml
services:
  api:
    build: .
    develop:
      watch:
        - action: sync
          path: .
          target: /app
        - action: rebuild
          path: requirements.txt
```

Run `docker compose watch` (or `docker compose up --watch`). Code changes are copied in (the app must still reload them, for example with Flask's debug mode, or use the `sync+restart` action to restart the container); a change to `requirements.txt` triggers a rebuild. It works well on Windows and macOS, where bind mounts can be slow.

## Profiles

Some services are only needed sometimes, such as a database admin tool:

```yaml
  adminer:
    image: adminer:4
    ports:
      - "127.0.0.1:8080:8080"
    profiles: [tools]
```

`docker compose up -d` ignores it; `docker compose --profile tools up -d` includes it.

## Other settings worth knowing

- `restart: unless-stopped` for services that should survive crashes and reboots.
- Several services can share a named volume or use separate ones; database data should have its own.
- `docker compose run --rm api pytest` starts a one-off container for a service (handy for tests and migrations).

## Common mistakes

- **Committing `.env`** with real secrets.
- **Leaving dev settings in `compose.yaml`** (debug mode, published database ports) so they reach production.
- **Expecting `.env` values inside containers automatically.** `.env` feeds `${}` in the Compose file; use `environment:` or `env_file:` to pass values into containers.
- **Bind-mounting over files the image needs**, for example mounting your project over a folder where the image installed something.

## Try it

1. Change the `db` service so the password comes from `.env` and Compose refuses to start without it.
2. Where would you put "publish the database on 127.0.0.1:5432", and why?

Possible answers: 1. `POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?missing}` in `compose.yaml`, and `POSTGRES_PASSWORD=...` in an ignored `.env`. 2. In `compose.override.yaml`: it's a development convenience that shouldn't exist in production.

## Summary

- `${VAR}`, `${VAR:-default}` and `${VAR:?error}` pull values from the shell or `.env`; keep `.env` out of Git.
- `compose.override.yaml` is merged automatically: use it for development settings.
- Bind mounts or Compose Watch give fast feedback without rebuilding.
- Profiles keep optional services out of the default start.

## Key terms

- **Interpolation:** Replacing `${NAME}` in the Compose file with a value.
- **Override file:** A Compose file merged on top of another.
- **Compose Watch:** Syncing or rebuilding automatically when files change.
- **Profile:** A label that makes a service start only when requested.
