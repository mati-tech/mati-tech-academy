---
title: State and remote backends
module: 3
position: 1
minutes: 30
objectives:
  - Store state remotely with encryption and locking
  - Inspect state with terraform state commands
  - Move, remove and recover state safely
  - Explain what to do when a lock is stuck
skills: [terraform-state-modules]
sources:
  - title: "Terraform documentation: Backend configuration"
    url: https://developer.hashicorp.com/terraform/language/backend
  - title: "Terraform documentation: S3 backend"
    url: https://developer.hashicorp.com/terraform/language/backend/s3
  - title: "Terraform documentation: terraform state commands"
    url: https://developer.hashicorp.com/terraform/cli/commands/state
---

## Why this matters

With local state, only the person with the file can safely change the infrastructure, a lost laptop means Terraform no longer knows what it manages, and two people applying at once can corrupt everything. Remote state with locking is the first thing to set up for any shared project.

## Remote backends

A **backend** decides where state lives. Common choices:

| Backend | Locking |
| --- | --- |
| **S3** (AWS) | S3 lock file (`use_lockfile = true`, Terraform 1.10+); older setups use a DynamoDB table |
| **azurerm** (Azure Blob Storage) | Blob leases |
| **gcs** (Google Cloud Storage) | Built in |
| **HCP Terraform** / Terraform Enterprise, Spacelift, env0, Scalr | Built in, plus runs, policies and a UI |
| **pg** (PostgreSQL), **http**, **kubernetes** | Built in or depends |

```hcl
terraform {
  backend "s3" {
    bucket       = "mati-tech-terraform-state"
    key          = "academy/prod/terraform.tfstate"
    region       = "eu-central-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

The state bucket itself should have **versioning** (to recover old state), **encryption**, **blocked public access**, and access limited to the people and pipelines that run Terraform. Create it once, by hand or with a small separate "bootstrap" configuration, because a configuration can't store its state in a bucket it hasn't created yet.

Backend blocks can't use variables. Pass different values per environment with partial configuration: `terraform init -backend-config=prod.s3.tfbackend`.

Moving from local to remote: add the backend block, run `terraform init`, and answer "yes" to copy the existing state.

## Locking

When someone runs plan or apply, Terraform takes a **lock**; a second run waits or fails with "Error acquiring the state lock" and shows who holds it. If a run crashed and left a stale lock, and you're **sure** nothing is running, release it with `terraform force-unlock <LOCK_ID>`.

## Inspecting state

```bash
terraform state list                         # all managed resources
terraform state show aws_instance.web        # attributes of one resource
terraform show                               # whole state in readable form
terraform output                             # outputs
```

## Changing state (carefully)

These commands change what Terraform manages, not the real infrastructure:

| Command | Use |
| --- | --- |
| `terraform state mv A B` | A resource was renamed or moved into a module (prefer `moved` blocks, lesson 4.3) |
| `terraform state rm A` | Stop managing a resource **without deleting it** (prefer `removed` blocks in Terraform 1.7+) |
| `terraform import` / `import` blocks | Start managing an existing resource (lesson 4.3) |
| `terraform apply -refresh-only` | Update state to match reality after drift, without changing infrastructure |
| `terraform apply -replace=aws_instance.web` | Force recreation of a broken resource |

Before any manual state operation: make sure nobody else is running Terraform, back up the state (`terraform state pull > backup.tfstate`), and run a plan afterwards to check you get what you expect.

## Recovering

- **Corrupted or wrong state:** restore a previous version from the versioned bucket, then plan.
- **Lost state, infrastructure still exists:** import the resources again (painful; versioning avoids this).
- **Never** hand-edit the JSON unless you've exhausted the commands and have backups.

## Keep state small

One giant state for everything means slow plans, a wide blast radius and everyone waiting on one lock. Split by **environment** and by **layer** (network, data, applications), each with its own state key. Pass values between them with outputs and data sources.

## Common mistakes

- **Local state on a shared project.**
- **A state bucket without versioning or with broad access.** State contains secrets.
- **`force-unlock` while someone is actually applying.**
- **`state rm` expecting it to delete the resource.** It doesn't.

## Try it

1. Two engineers run `terraform apply` at the same moment with an S3 backend and locking. What happens?
2. You want Terraform to stop managing an S3 bucket that another team will now own, without deleting it. What do you do?

Possible answers: 1. The first gets the lock; the second fails with "Error acquiring the state lock" showing who holds it, and should wait and re-plan. 2. Remove the resource block from your code and add a `removed { from = aws_s3_bucket.x  lifecycle { destroy = false } }` block (or run `terraform state rm aws_s3_bucket.x`), then check the plan shows no destroy. The other team imports it into their configuration.

## Summary

- Use a remote backend with encryption, versioning, restricted access and locking.
- Inspect with `state list/show`; change state only with commands, after a backup and with nobody else running.
- `force-unlock` only stale locks; `state rm` and `removed` stop managing without deleting.
- Split state by environment and layer to limit blast radius.

## Key terms

- **Backend:** Where Terraform stores state and how it locks it.
- **State lock:** Prevents concurrent operations on the same state.
- **Blast radius:** How much can be affected by one change or mistake.
- **Refresh-only:** An apply that updates state to match reality without changing resources.
