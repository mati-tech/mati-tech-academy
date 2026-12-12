---
title: Writing and using modules
module: 3
position: 2
minutes: 35
objectives:
  - Create a reusable module with inputs, outputs and a README
  - Call modules from local paths, Git and the registry with pinned versions
  - Design module interfaces that are easy to use
  - Decide when a module is worth creating
skills: [terraform-state-modules]
sources:
  - title: "Terraform documentation: Modules"
    url: https://developer.hashicorp.com/terraform/language/modules
  - title: "Terraform documentation: Module sources"
    url: https://developer.hashicorp.com/terraform/language/modules/sources
  - title: "Terraform Registry: AWS VPC module"
    url: https://registry.terraform.io/modules/terraform-aws-modules/vpc/aws/latest
---

## Why this matters

Without modules, every team writes its own slightly different web server, bucket or network, and fixing a security problem means editing twenty copies. A **module** packages a pattern once (with your organisation's standards built in) and lets everyone use it with a few inputs.

## A module is a folder

Any directory of `.tf` files is a module. The one you run Terraform in is the root module; others are **child modules** you call:

```text
modules/
  static-site/
    main.tf
    variables.tf
    outputs.tf
    versions.tf
    README.md
envs/
  prod/
    main.tf
```

```hcl
# modules/static-site/variables.tf
variable "name" {
  description = "Site name, used in resource names"
  type        = string
}
variable "tags" {
  type    = map(string)
  default = {}
}

# modules/static-site/main.tf
resource "aws_s3_bucket" "site" {
  bucket = "${var.name}-site"
  tags   = var.tags
}

resource "aws_s3_bucket_public_access_block" "site" {
  bucket                  = aws_s3_bucket.site.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "site" {
  bucket = aws_s3_bucket.site.id
  versioning_configuration { status = "Enabled" }
}

# modules/static-site/outputs.tf
output "bucket_name" { value = aws_s3_bucket.site.bucket }
output "bucket_arn"  { value = aws_s3_bucket.site.arn }
```

Calling it:

```hcl
# envs/prod/main.tf
module "docs_site" {
  source = "../../modules/static-site"
  name   = "academy-docs"
  tags   = { environment = "prod" }
}

output "docs_bucket" { value = module.docs_site.bucket_name }
```

Run `terraform init` after adding a module. Resources inside appear in state as `module.docs_site.aws_s3_bucket.site`. Every user now gets blocked public access and versioning without having to remember them.

## Module sources and versions

```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"      # public registry
  version = "~> 6.0"
  # ...
}

module "site" {
  source = "git::https://github.com/mati-tech/terraform-modules.git//static-site?ref=v1.4.0"   # Git tag
}
```

**Always pin versions** (registry `version`, Git `ref` to a tag). Release module changes with semantic versioning: patch for fixes, minor for new optional inputs, major for breaking changes. Read community modules before using them: you're responsible for what they create.

## Designing good modules

- **One clear purpose** ("a private bucket with our standards", "a service on our container platform"), not "everything for team X".
- **Few required inputs, safe defaults.** Secure by default (encryption on, public access off).
- **Types, descriptions and validation** on every variable.
- **Outputs** for whatever callers need to connect other things (IDs, ARNs, names, URLs).
- **No provider blocks inside reusable modules**; let the caller configure providers.
- **A README** with an example, generated input/output docs (`terraform-docs`), and a changelog.
- **Don't wrap a single resource** with the same inputs; that adds a layer and no value.

## Module composition

Build bigger things by passing one module's outputs into another, rather than nesting modules deeply:

```hcl
module "network" {
  source = "../../modules/network"
  cidr   = "10.20.0.0/16"
}

module "app" {
  source     = "../../modules/app"
  vpc_id     = module.network.vpc_id
  subnet_ids = module.network.private_subnet_ids
}
```

## Common mistakes

- **Unpinned module sources**, so a change in someone else's repository changes your production.
- **Giant modules with dozens of boolean switches.**
- **Renaming resources inside a released module** without `moved` blocks, which destroys and re-creates them for every user.
- **Hard-coded regions, accounts or names** inside modules.

## Try it

1. Your team creates the same three resources (bucket, access block, versioning) in eight places. What would a module's interface look like?
2. Why is `source = "git::https://...//modules/site"` without `?ref=` risky?

Possible answers: 1. A module with required `name`, optional `tags`, maybe optional `lifecycle_days` and `kms_key_arn`, all secure by default, outputting `bucket_name` and `bucket_arn`; the eight places become eight short module calls. 2. It follows the default branch, so any push to that repository changes what your next plan does, possibly breaking or replacing resources. Pin to a tag.

## Summary

- A module is a folder of `.tf` files with variables (inputs) and outputs.
- Call modules from local paths, Git or registries, always with pinned versions.
- Good modules have one purpose, safe defaults, typed and documented inputs, useful outputs and no provider blocks.
- Compose modules by passing outputs to inputs.

## Key terms

- **Module:** A reusable folder of Terraform configuration.
- **Child module:** A module called from another module.
- **Module source:** Where a module is fetched from.
- **Semantic versioning:** MAJOR.MINOR.PATCH version numbers that signal the kind of change.
