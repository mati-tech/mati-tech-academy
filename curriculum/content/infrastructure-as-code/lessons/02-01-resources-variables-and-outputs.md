---
title: Resources, variables and outputs
module: 2
position: 1
minutes: 30
objectives:
  - Declare input variables with types, defaults, descriptions and validation
  - Set variables with tfvars files, environment variables and the command line
  - Use locals to avoid repetition
  - Expose outputs and mark sensitive values
skills: [infrastructure-as-code]
sources:
  - title: "Terraform documentation: Input variables"
    url: https://developer.hashicorp.com/terraform/language/values/variables
  - title: "Terraform documentation: Output values"
    url: https://developer.hashicorp.com/terraform/language/values/outputs
  - title: "Terraform documentation: Local values"
    url: https://developer.hashicorp.com/terraform/language/values/locals
---

## Why this matters

Hard-coded values make code impossible to reuse: a configuration with `"t3.micro"` and `"eu-central-1"` written everywhere can't become a staging or production environment without copy-pasting. Variables are inputs, locals are internal helpers, and outputs are what a configuration returns, just like a function's parameters, local variables and return values.

## Input variables

```hcl
# variables.tf
variable "environment" {
  description = "Deployment environment name"
  type        = string

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}

variable "instance_type" {
  description = "Server size"
  type        = string
  default     = "t3.micro"
}

variable "allowed_cidrs" {
  description = "Networks allowed to reach the admin port"
  type        = list(string)
  default     = []
}

variable "tags" {
  type    = map(string)
  default = {}
}

variable "db_password" {
  type      = string
  sensitive = true          # hidden in plan and apply output
}
```

Types: `string`, `number`, `bool`, `list(...)`, `set(...)`, `map(...)`, `object({...})`, `tuple([...])`. Use them: wrong inputs fail early with a clear message.

```hcl
variable "server" {
  type = object({
    size     = string
    disk_gb  = number
    public   = optional(bool, false)
  })
}
```

Use a variable as `var.instance_type`.

## Setting values

From lowest to highest priority:

1. `default` in the declaration.
2. `terraform.tfvars` or `*.auto.tfvars` files (loaded automatically).
3. `-var-file=prod.tfvars` on the command line.
4. `-var="instance_type=t3.small"` on the command line.

Environment variables `TF_VAR_name` are read just after the defaults (so files and `-var` override them); they're handy for secrets in CI: `export TF_VAR_db_password=...`.

```hcl
# prod.tfvars
environment   = "prod"
instance_type = "t3.medium"
allowed_cidrs = ["203.0.113.0/24"]
tags = {
  team  = "platform"
  owner = "mati"
}
```

If a required variable (no default) has no value, Terraform asks interactively; in CI that's an error, which is what you want.

## Locals

```hcl
locals {
  name_prefix = "academy-${var.environment}"
  common_tags = merge(var.tags, {
    environment = var.environment
    managed_by  = "terraform"
  })
}

resource "aws_s3_bucket" "uploads" {
  bucket = "${local.name_prefix}-uploads"
  tags   = local.common_tags
}
```

Locals compute a value once and give it a name. Don't overuse them: a local that's used once and just renames something adds indirection.

## Outputs

```hcl
# outputs.tf
output "bucket_name" {
  description = "Name of the uploads bucket"
  value       = aws_s3_bucket.uploads.bucket
}

output "db_connection_string" {
  value     = "postgresql://app:${var.db_password}@${aws_db_instance.main.address}/app"
  sensitive = true
}
```

Outputs are printed after apply, available with `terraform output` (and `terraform output -json` for scripts), and are how modules return values (lesson 3.2). Sensitive outputs are hidden in normal output but **still stored in state in plain text**.

## A common file layout

```text
main.tf          # resources
variables.tf     # input variables
outputs.tf       # outputs
versions.tf      # terraform and required_providers blocks
providers.tf     # provider configuration
terraform.tfvars # values (no secrets)
```

Terraform doesn't care about file names; this is a convention that helps people.

## Common mistakes

- **Secrets in `.tfvars` files committed to Git.** Use `TF_VAR_` variables from a secret store, or a secrets manager (lesson 4.2).
- **No types or descriptions**, so users guess what to pass.
- **Thinking `sensitive = true` encrypts the value.** It only hides it in output.
- **Defaults for values that must be chosen deliberately**, such as the environment name.

## Try it

1. Write a variable `replicas` of type number with a default of 2 that rejects values below 1 or above 10.
2. `terraform.tfvars` sets `instance_type = "t3.small"` and you run `terraform apply -var="instance_type=t3.large"`. Which value is used?

Possible answers: 1. `variable "replicas" { type = number  default = 2  validation { condition = var.replicas >= 1 && var.replicas <= 10  error_message = "replicas must be between 1 and 10." } }` (on separate lines). 2. `t3.large`: `-var` on the command line has the highest priority.

## Summary

- Variables are typed inputs with descriptions, defaults and validation; set them with tfvars files, `TF_VAR_` environment variables or `-var`.
- Locals name computed values; outputs return values to people, scripts and parent modules.
- `sensitive` hides values in output but not in state.

## Key terms

- **Input variable:** A parameter of a configuration or module.
- **tfvars file:** A file of variable values.
- **Local value:** A named expression inside a module.
- **Output value:** A value exported by a configuration or module.
- **Sensitive:** A flag that hides a value from CLI output.
