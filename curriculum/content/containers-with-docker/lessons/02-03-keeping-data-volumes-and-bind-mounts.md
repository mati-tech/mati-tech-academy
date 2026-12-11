---
title: "Keeping data: volumes and bind mounts"
module: 2
position: 3
minutes: 30
objectives:
  - Explain why container data disappears and when that matters
  - Use named volumes to keep database data
  - Use bind mounts to share files with the host during development
  - Back up a volume
skills: [docker-containers]
sources:
  - title: "Docker documentation: Volumes"
    url: https://docs.docker.com/engine/storage/volumes/
  - title: "Docker documentation: Bind mounts"
    url: https://docs.docker.com/engine/storage/bind-mounts/
  - title: "Docker Official Image: postgres"
    url: https://hub.docker.com/_/postgres
---

## Why this matters

Remove a database container without a volume and every row is gone. Containers are meant to be thrown away and replaced, so any data that must survive has to live **outside** the container. Docker gives you two main tools for that.

## The problem

```bash
docker run -d --name db -e POSTGRES_PASSWORD=dev postgres:17
# ... create tables and add data ...
docker rm -f db
docker run -d --name db -e POSTGRES_PASSWORD=dev postgres:17
# the data is gone
```

The data was in the container's writable layer, which was deleted with the container.

## Named volumes

A **volume** is storage managed by Docker, separate from any container:

```bash
docker volume create pgdata
docker run -d --name db \
  -e POSTGRES_PASSWORD=dev \
  -v pgdata:/var/lib/postgresql/data \
  postgres:17
```

`-v pgdata:/var/lib/postgresql/data` mounts the volume `pgdata` at the folder where PostgreSQL 17 keeps its data. Now you can remove the container, start a new one with the same `-v`, and the data is still there. That's also how you **upgrade** a container: replace it, keep the volume. (Major PostgreSQL upgrades, such as 17 to 18, also need a data migration; and the postgres 18 image uses a different data path, so always check the image's documentation for the right folder.)

```bash
docker volume ls
docker volume inspect pgdata
docker volume rm pgdata          # deletes the data permanently
docker volume prune              # removes unused volumes: be careful
```

If you name a volume in `-v` that doesn't exist, Docker creates it. If you give no name at all, many images (including postgres) still create an **anonymous volume** with a random name, which is easy to lose track of. Always name the volumes you care about.

Use the longer `--mount` form when you want to be explicit:

```bash
--mount type=volume,source=pgdata,target=/var/lib/postgresql/data
```

## Bind mounts

A **bind mount** maps a folder from **your computer** into the container:

```bash
docker run -d --name site -p 8080:80 \
  -v "$(pwd)/site:/usr/share/nginx/html:ro" \
  nginx:1.27
```

Edit `site/index.html` on your computer, refresh the browser, and nginx serves the new version immediately. `:ro` makes the mount read-only for the container.

The left side must be an **absolute path** (that's why `$(pwd)` is used; in PowerShell use `${PWD}`). If it doesn't start with `/` (or a drive letter on Windows), Docker treats it as a volume name instead.

| | Named volume | Bind mount |
| --- | --- | --- |
| Managed by | Docker | You (a host folder) |
| Best for | Database and app data in any environment | Source code and config during development |
| Portable | Yes, same command works everywhere | Depends on host folder layout |
| Performance on Docker Desktop | Fast | Can be slower on Windows/macOS |

## Backing up a volume

A common trick is to run a temporary container that mounts both the volume and a host folder:

```bash
docker run --rm \
  -v pgdata:/data:ro \
  -v "$(pwd):/backup" \
  alpine tar czf /backup/pgdata.tar.gz -C /data .
```

For databases, a **logical dump** is safer than copying files of a running database:

```bash
docker exec db pg_dump -U postgres postgres > backup.sql
```

## Common mistakes

- **Wrong path inside the container.** If you mount at the wrong folder, the database writes somewhere else and the volume stays empty. Check the image docs.
- **Relative bind mount paths.** `-v site:/usr/share/nginx/html` creates a volume called `site`, not a bind mount.
- **Running `docker volume prune` casually.** It deletes data permanently.
- **File permission errors with bind mounts** on Linux: the container user may not be allowed to read or write your folder.

## Try it

1. Start PostgreSQL with a named volume, create a table, remove the container, start a new one with the same volume and check the table still exists.
2. Which would you use for: (a) the files of a website you're editing, (b) a production database?

Possible answers: 1. Use `docker exec -it db psql -U postgres -c "CREATE TABLE notes(id int);"`, then `docker rm -f db`, run the same `docker run` again, and `docker exec -it db psql -U postgres -c "\dt"` lists `notes`. 2. (a) A bind mount, so edits appear immediately. (b) A named volume (plus regular backups).

## Summary

- Data in the writable layer dies with the container.
- Named volumes (`-v name:/path`) keep data across container replacements; name them.
- Bind mounts (`-v /abs/host/path:/path`) share host folders, mostly for development.
- Back up volumes with a temporary container or, for databases, with a dump.

## Key terms

- **Volume:** Docker-managed storage that outlives containers.
- **Anonymous volume:** A volume with a random name, created automatically.
- **Bind mount:** A host folder mounted into a container.
- **Logical dump:** A database export (such as `pg_dump` output) that can be restored elsewhere.
