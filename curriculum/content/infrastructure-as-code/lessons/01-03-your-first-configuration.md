---
title: Your first configuration
module: 1
position: 3
minutes: 35
objectives:
  - Install Terraform or OpenTofu and set up an editor
  - Write a configuration with the local and random providers
  - Run init, fmt, validate, plan, apply and destroy
  - Set up .gitignore and a lock file correctly
skills: [infrastructure-as-code]
sources:
  - title: "Terraform documentation: Install Terraform"
    url: https://developer.hashicorp.com/terraform/install
  - title: "OpenTofu documentation: Installing OpenTofu"
    url: https://opentofu.org/docs/intro/install/
  - title: "Terraform documentation: Dependency lock file"
    url: https://developer.hashicorp.com/terraform/language/files/dependency-lock
---

## Why this matters

The best way to understand the plan/apply cycle is to run it on something harmless. We'll manage files on your own computer and generate random values, which needs no cloud account and costs nothing. Every command here is exactly what you'll use with real clouds later.

## Install

- **Terraform:** download from developer.hashicorp.com/terraform/install, or `brew install hashicorp/tap/terraform` (macOS), `choco install terraform` (Windows), or the HashiCorp apt/yum repository (Linux).
- **OpenTofu:** opentofu.org/docs/intro/install (`brew install opentofu`, `snap install --classic opentofu`, or the install script). Use `tofu` wherever this course says `terraform`.

Check with `terraform version`. In VS Code, install the HashiCorp Terraform (or OpenTofu) extension for highlighting and formatting.

## The configuration

Create a folder `hello-iac` with a file `main.tf`:

```hcl
terraform {
  required_version = ">= 1.6"
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}

resource "random_pet" "server_name" {
  length = 2
}

resource "local_file" "motd" {
  filename = "${path.module}/out/motd.txt"
  content  = "Welcome to ${random_pet.server_name.id}, managed by Terraform.\n"
}

output "server_name" {
  value = random_pet.server_name.id
}
```

`random_pet` generates a name like `brave-otter`; `local_file` writes a file using it. The reference `random_pet.server_name.id` also tells Terraform to create the name **before** the file.

## Run it

```bash
terraform init        # downloads the local and random providers, writes .terraform.lock.hcl
terraform fmt         # formats the files in the standard style
terraform validate    # checks syntax and references
terraform plan        # shows: 2 to add
terraform apply       # type "yes"
cat out/motd.txt
terraform output server_name
```

The apply ends with lines like:

```text
Apply complete! Resources: 2 added, 0 changed, 0 destroyed.

Outputs:

server_name = "brave-otter"
```

(Your name will differ: it's random.)

## Experiment with changes

1. **Run `terraform plan` again:** "No changes. Your infrastructure matches the configuration." That's idempotence.
2. **Change the content** text and plan: the `local_file` must be **replaced** (`-/+`), because this resource can't be updated in place. The pet name stays the same: it's stored in state.
3. **Delete `out/motd.txt` by hand** and plan: Terraform notices the file is missing (it refreshes state against reality) and plans to create it again. That's drift being corrected.
4. **Change `length = 3`** and plan: a new pet name, so the file changes too. Dependencies flow through references.
5. **`terraform destroy`** removes both, and the state becomes empty.

## What's in the folder

| File or folder | Commit to Git? |
| --- | --- |
| `*.tf` | Yes |
| `.terraform.lock.hcl` (exact provider versions and checksums) | **Yes**, so everyone uses the same provider builds |
| `.terraform/` (downloaded providers) | No |
| `terraform.tfstate`, `terraform.tfstate.backup` | **No** (may hold secrets; use a remote backend) |
| `*.tfplan` | No |
| `*.tfvars` with secrets | No |

A typical `.gitignore`:

```text
.terraform/
*.tfstate
*.tfstate.*
*.tfplan
crash.log
*.auto.tfvars
secrets.tfvars
```

## Common mistakes

- **Not running `init`** after adding a provider ("provider not installed").
- **Committing `.terraform/` or state files.**
- **Not committing the lock file**, so teammates get different provider versions.
- **Running commands in the wrong directory**: Terraform only reads `.tf` files in the current folder.

## Try it

1. You change only a comment in `main.tf`. What will `terraform plan` show?
2. A colleague clones your repository and runs `terraform plan` immediately. What happens and what should they run?

Possible answers: 1. No changes: comments don't affect resources. 2. It fails because providers aren't installed and the backend isn't initialised; they should run `terraform init` first (and, with the local state you used here, they'd see a plan to create everything, because the state isn't in Git, which is why teams use remote state).

## Summary

- Install Terraform or OpenTofu; the local and random providers let you practise without a cloud.
- The cycle is init → fmt → validate → plan → apply → (destroy).
- References create dependencies; plans show replacements; Terraform corrects drift it can see.
- Commit `.tf` files and the lock file; never commit `.terraform/`, state or secret variable files.

## Key terms

- **Root module:** The `.tf` files in the directory where you run Terraform.
- **Output:** A value Terraform prints and makes available after apply.
- **Lock file:** `.terraform.lock.hcl`, recording exact provider versions and checksums.
- **Refresh:** Reading the real state of resources to compare with the recorded state.
