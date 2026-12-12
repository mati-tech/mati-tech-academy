---
title: A reusable module with remote state
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

1. Write a module `secure-bucket` (cloud) or `app-config` (local provider) with: at least three typed and documented variables with safe defaults, at least two outputs, secure settings built in (for a bucket: encryption, versioning, blocked public access), and a README with an example.
2. Add a `tests/` folder with at least two `terraform test` run blocks using `command = plan`.
3. Create `envs/dev` and `envs/prod` that both call the module with different inputs.
4. Configure a remote backend with locking for both environments (S3 with `use_lockfile`, Azure Blob, GCS, HCP Terraform free tier or the `pg` backend on a local PostgreSQL), each with its own key.
5. Tag a module version (`v1.0.0`) and call it from prod by Git tag while dev uses the local path.
6. Make a backwards-compatible change (a new optional variable), release `v1.1.0`, upgrade dev only, and show the plans for both environments.

## What to hand in

A link to your repository and a text answer showing: `terraform test` output, the backend configuration (without secrets), evidence of locking (for example an "Error acquiring the state lock" message from a second concurrent run) and the plans from step 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Module interface: types, descriptions, defaults, outputs, README | 6 |
| Secure defaults built into the module | 4 |
| Tests that pass and check meaningful behaviour | 4 |
| Two environments with separate remote, locked state | 6 |
| Versioning and controlled upgrade | 5 |
