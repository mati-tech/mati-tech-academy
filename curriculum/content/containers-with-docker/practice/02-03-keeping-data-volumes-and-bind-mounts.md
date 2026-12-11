---
title: A database that survives
kind: homework
submit: text
points: 15
minutes: 60
---

## Task

1. Create a named volume `librarydata`.
2. Start `postgres:17` named `librarydb` with:
   - the volume mounted at `/var/lib/postgresql/data`,
   - the password and the database name `library` set with an **env file** (not `-e`),
   - port 5432 published **only on 127.0.0.1**.
3. With `docker exec`, use `psql` to create a table `books (id serial primary key, title text not null, author text)` and insert three books.
4. Remove the container with `docker rm -f librarydb`. Start a new one with the same command and show that the three books are still there.
5. Make a backup with `pg_dump` into a file `library.sql` on your computer.
6. Explain in 3–5 sentences: what would have happened in step 4 without the volume, why the port is bound to 127.0.0.1, and why the env file must not be committed to Git.

## What to hand in

Your env file **with the password replaced by `***`**, all commands, the `SELECT` output after step 4, the first lines of `library.sql`, and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Volume, env file and localhost-only port used correctly | 4 |
| Table created and data inserted | 3 |
| Data shown to survive container replacement | 3 |
| Backup created with pg_dump | 2 |
| Clear, correct explanation | 3 |
