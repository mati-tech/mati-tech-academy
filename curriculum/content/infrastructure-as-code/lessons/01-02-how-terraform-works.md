---
title: How Terraform works
module: 1
position: 2
minutes: 30
objectives:
  - Describe providers, resources and configuration files
  - Explain the write, plan, apply workflow
  - Explain what state is and why it matters
  - Read a plan and recognise create, update, replace and destroy
skills: [infrastructure-as-code]
sources:
  - title: "Terraform documentation: Core workflow"
    url: https://developer.hashicorp.com/terraform/intro/core-workflow
  - title: "Terraform documentation: State"
    url: https://developer.hashicorp.com/terraform/language/state
  - title: "Terraform Registry: providers"
    url: https://registry.terraform.io/browse/providers
---

## Why this matters

Terraform will create, change and delete real things that cost money and hold data. Knowing exactly how it decides what to do, and how to read its plan before saying "yes", is what separates safe IaC from accidents.

## The pieces

- **Configuration:** `.tf` files written in **HCL** (HashiCorp Configuration Language). All `.tf` files in a directory form one configuration (a **root module**).
- **Providers:** plugins that talk to an API: `aws`, `azurerm`, `google`, `kubernetes`, `cloudflare`, `github`, `docker`, even `local` (files) and `random`. There are thousands on the Terraform Registry.
- **Resources:** the things to manage, such as a server, a DNS record or a storage bucket. Each has a **type** and a **local name**: `aws_instance.web`.
- **State:** a file where Terraform records which real resources belong to which resource blocks, with their IDs and attributes.

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "eu-central-1"
}

resource "aws_s3_bucket" "reports" {
  bucket = "mati-tech-reports-2026"
}
```

## The workflow

1. **Write** configuration.
2. **`terraform init`**: downloads providers (and modules), sets up the backend. Run it once per directory and after changing providers.
3. **`terraform plan`**: compares configuration, state and reality, then shows what it would do. Nothing changes yet.
4. **`terraform apply`**: shows the plan again and asks for confirmation, then makes the API calls and updates state.
5. **`terraform destroy`**: removes everything in this configuration (use with great care).

```text
config (.tf)  ─┐
state         ─┼─►  plan  ─►  you review  ─►  apply  ─►  real infrastructure + updated state
reality (API) ─┘
```

Save a plan to a file and apply exactly that plan, so what you reviewed is what runs: `terraform plan -out=tfplan`, then `terraform apply tfplan`.

## Reading a plan

```text
Terraform will perform the following actions:

  # aws_s3_bucket.reports will be created
  + resource "aws_s3_bucket" "reports" {
      + bucket = "mati-tech-reports-2026"
      + id     = (known after apply)
      ...
    }

  # aws_instance.web must be replaced
-/+ resource "aws_instance" "web" {
      ~ ami = "ami-0aaa..." -> "ami-0bbb..." # forces replacement
      ...
    }

Plan: 2 to add, 0 to change, 1 to destroy.
```

| Symbol | Meaning |
| --- | --- |
| `+` | create |
| `~` | update in place |
| `-/+` or `+/-` | **replace** (destroy and re-create; the old resource and its data are lost) |
| `-` | destroy |

Always read the summary line and look for unexpected **destroy** or **replace**, especially for databases, disks and anything with data. "Forces replacement" tells you which attribute caused it.

## Why state matters

State lets Terraform know that `aws_instance.web` is the real instance `i-0123…`, track dependencies, and work out the minimal changes. Without it, Terraform would try to create everything again.

- State may contain **sensitive values** (passwords, keys) in plain text: protect it.
- A team needs **one shared state** with **locking** so two people don't apply at once (lesson 3.1).
- Never edit the state file by hand; use `terraform state` commands.

## Terraform and OpenTofu

In 2023 HashiCorp changed Terraform's licence to the Business Source License; the community forked the last open-source version as **OpenTofu** (Linux Foundation). The language and commands are almost identical (`tofu init`, `tofu plan`, `tofu apply`). Everything in this course works with either; new features differ slightly between them over time.

## Common mistakes

- **Applying without reading the plan**, or approving a plan with an unexpected destroy.
- **Committing state files** (`terraform.tfstate`) to Git, exposing secrets.
- **Unpinned provider versions**, so a new major version changes behaviour.
- **Changing resources in the console** after Terraform created them.

## Try it

1. A plan says `Plan: 0 to add, 1 to change, 0 to destroy.` with `~ tags`. Is it safe?
2. A plan shows `-/+ resource "aws_db_instance" "main"` with `# forces replacement` next to the engine version. What do you do?

Possible answers: 1. Usually yes: an in-place update of tags doesn't affect the resource's data, but still check it's the change you intended. 2. Stop. Replacing the database would delete it and its data. Find out why (an engine change that forces replacement), plan an upgrade path that doesn't replace it (for example an in-place supported upgrade or a migration with backups), and consider `prevent_destroy` (lesson 2.3).

## Summary

- Terraform uses providers to manage resources declared in HCL files.
- The workflow is init, plan, review, apply; save plans to apply exactly what you reviewed.
- Plans show create (+), update (~), replace (-/+) and destroy (−); watch for replacements of anything with data.
- State maps code to real resources; protect it, share it with locking, never edit by hand.

## Key terms

- **HCL:** HashiCorp Configuration Language, used in `.tf` files.
- **Provider:** A plugin that lets Terraform manage a particular API.
- **Resource:** A piece of infrastructure managed by Terraform.
- **Plan:** The list of changes Terraform proposes.
- **State:** Terraform's record of the real resources it manages.
- **OpenTofu:** An open-source fork of Terraform.
