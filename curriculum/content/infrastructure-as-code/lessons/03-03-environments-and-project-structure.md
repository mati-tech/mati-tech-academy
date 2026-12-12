---
title: Environments and project structure
module: 3
position: 3
minutes: 30
objectives:
  - Separate dev, staging and production safely
  - Compare directory-per-environment layouts with workspaces
  - Structure a repository by environment and layer
  - Promote changes from one environment to the next
skills: [terraform-state-modules]
sources:
  - title: "Terraform documentation: Workspaces"
    url: https://developer.hashicorp.com/terraform/language/state/workspaces
  - title: "HashiCorp: Terraform recommended practices"
    url: https://developer.hashicorp.com/terraform/cloud-docs/recommended-practices
  - title: "Google Cloud: Best practices for using Terraform"
    url: https://cloud.google.com/docs/terraform/best-practices/general-style-structure
---

## Why this matters

You want to test a change in development, check it in staging, then apply exactly the same change in production, while making it hard to damage production by mistake. How you lay out environments decides how safe and how simple that is.

## Goals

- Environments are built from the **same modules**, differing only in **inputs** (sizes, counts, names).
- Each environment has its **own state** (and ideally its own cloud account or subscription), so a mistake in dev can't touch prod.
- It's obvious which environment a command will affect.

## Option 1: a directory per environment (recommended for most teams)

```text
infra/
  modules/
    network/
    app/
    database/
  envs/
    dev/
      main.tf          # module calls
      backend.tf       # key = "academy/dev/terraform.tfstate"
      terraform.tfvars # small sizes
    staging/
      ...
    prod/
      main.tf
      backend.tf       # key = "academy/prod/terraform.tfstate"
      terraform.tfvars # bigger sizes, more replicas
```

```hcl
# envs/prod/main.tf
module "network" {
  source = "../../modules/network"
  cidr   = "10.30.0.0/16"
}

module "app" {
  source        = "../../modules/app"
  environment   = "prod"
  instance_type = var.instance_type
  min_size      = 3
  subnet_ids    = module.network.private_subnet_ids
}
```

You `cd envs/prod` to work on production: hard to confuse. Each environment can use different credentials and different reviewers. The small duplication (module calls) is explicit and readable. Tools such as **Terragrunt** reduce this duplication further if it grows.

## Option 2: workspaces

CLI workspaces keep **multiple states for one configuration**:

```bash
terraform workspace new staging
terraform workspace select staging
terraform apply -var-file=staging.tfvars
```

```hcl
locals {
  instance_type = terraform.workspace == "prod" ? "t3.medium" : "t3.micro"
}
```

Workspaces are good for short-lived copies of the same thing (a test environment per feature branch). For long-lived dev/staging/prod they have downsides: the same backend and credentials for all environments, the current workspace is easy to forget, and environments can't differ in structure. (HCP Terraform "workspaces" are a different, richer concept: one per configuration and environment.)

## Layers

Split each environment by how often things change and how risky they are:

```text
envs/prod/
  10-network/     # VPC, subnets, DNS zones: rarely changes
  20-data/        # databases, buckets: prevent_destroy, careful reviews
  30-apps/        # services: changes often
```

Each layer has its own state; later layers read earlier ones' outputs (data sources by tag or name, or remote state). A typo in an app change then can't touch the database.

## Promoting changes

1. Change a **module** (or its version) in a pull request.
2. CI runs plans for dev, staging and prod and posts them (module 6).
3. Apply to dev, then staging; check they work.
4. Apply the same commit to prod after approval.

With versioned modules, environments can pin different versions: prod uses `v1.4.0` while staging tries `v1.5.0`. Promotion means updating prod's `ref`.

## Naming and tagging

Include the environment in resource names (`academy-prod-api`) and tag everything with `environment`, `owner`, `managed_by = "terraform"` and a cost centre. Most providers support `default_tags` in the provider block so every resource gets them automatically:

```hcl
provider "aws" {
  region = "eu-central-1"
  default_tags {
    tags = { environment = "prod", managed_by = "terraform", owner = "platform" }
  }
}
```

## Common mistakes

- **One state for all environments**: a dev change plans against prod.
- **Forgetting which workspace is selected** and applying dev's change to prod.
- **Copying whole configurations** per environment instead of calling shared modules.
- **Environments that differ by hand-made changes** nobody recorded.

## Try it

1. Sketch a repository layout for an app with a network, a PostgreSQL database and two services, in dev and prod.
2. Your team uses CLI workspaces for dev and prod with the same AWS credentials. Name two risks and a better setup.

Possible answers: 1. `modules/{network,database,service}` and `envs/{dev,prod}/{10-network,20-database,30-services}`, each folder with its own backend key and tfvars, calling the shared modules. 2. Applying to prod while thinking you're in dev, and dev credentials being able to change prod. Better: a directory per environment with separate state keys, and separate accounts or roles for prod with stricter permissions and approvals.

## Summary

- Build every environment from the same modules with different inputs and separate state.
- Directory-per-environment is explicit and safe; CLI workspaces suit short-lived copies.
- Split by layer (network, data, apps) to limit blast radius.
- Promote the same commit or module version from dev to staging to prod; tag everything.

## Key terms

- **Environment:** An independent copy of the system, such as dev, staging or prod.
- **Workspace (CLI):** A named state within one configuration.
- **Layer:** A group of resources with similar change frequency and risk, with its own state.
- **Promotion:** Moving a tested change to the next environment.
- **default_tags:** Provider setting that adds tags to every resource.
