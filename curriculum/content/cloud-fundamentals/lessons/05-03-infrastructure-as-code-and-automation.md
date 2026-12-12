---
title: Infrastructure as code and automation
module: 5
position: 3
minutes: 25
objectives:
  - Explain why infrastructure should be defined in code
  - Read and run a small Terraform or OpenTofu configuration
  - Use plan, apply and destroy safely
  - Keep state and secrets safe
skills: [cloud-operations-cost]
sources:
  - title: "Terraform documentation: Get started (AWS)"
    url: https://developer.hashicorp.com/terraform/tutorials/aws-get-started
  - title: "OpenTofu documentation"
    url: https://opentofu.org/docs/
  - title: "AWS CloudFormation User Guide"
    url: https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html
---

## Why this matters

Clicking through a console is fine for learning, but it doesn't scale and can't be reviewed: nobody remembers exactly which 40 settings they chose, and recreating the setup in another region after a disaster becomes guesswork. **Infrastructure as code (IaC)** describes networks, servers, databases and permissions in text files that are versioned in Git, reviewed like code and applied automatically.

## Benefits

- **Repeatable:** create identical test, staging and production environments.
- **Reviewable:** changes go through pull requests; you see exactly what will change.
- **Documented:** the code is the documentation of what exists.
- **Recoverable:** rebuild everything in another region (lesson 3.3).
- **Less drift:** manual changes are noticed and corrected.

## Tools

- **Terraform** and its open-source fork **OpenTofu**: one language (HCL) for many providers.
- Provider-specific: **AWS CloudFormation** and **CDK**, **Azure Bicep**, Google Cloud's **Infrastructure Manager**.
- **Pulumi**: infrastructure in general-purpose languages (Python, TypeScript).
- **Configuration management** (Ansible) configures software inside servers; IaC tools create the servers and cloud resources.

## A small Terraform example

`main.tf` creates a private, versioned bucket:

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

resource "aws_s3_bucket" "uploads" {
  bucket = "mati-course-uploads-2026"
  tags = {
    project     = "cloud-course"
    environment = "dev"
  }
}

resource "aws_s3_bucket_versioning" "uploads" {
  bucket = aws_s3_bucket.uploads.id
  versioning_configuration {
    status = "Enabled"
  }
}

output "bucket_name" {
  value = aws_s3_bucket.uploads.bucket
}
```

(The provider version shown was the current major version at the time of writing; check the Terraform Registry for the latest.)

The workflow (the same with `tofu` instead of `terraform`):

```bash
terraform init       # download the provider
terraform fmt        # format the files
terraform validate   # check syntax
terraform plan       # show what WOULD change: read it carefully
terraform apply      # make the changes (asks for confirmation)
terraform destroy    # delete everything this configuration created
```

`plan` is the safety net: lines with `+` will be created, `~` changed, `-` destroyed. A `-/+` ("must be replaced") on a database means data loss unless you're careful. In teams, `plan` runs automatically on every pull request and `apply` only after review.

## State

Terraform records what it created in a **state file**. It can contain sensitive values (passwords, keys), so:

- store state **remotely** with locking (for example an S3 bucket with locking, or Terraform/OpenTofu cloud services), not on a laptop;
- restrict access and enable encryption and versioning on the state storage;
- never commit state files to Git.

Keep secrets out of `.tf` files too: read them from a secrets manager, or let the service generate them (for example managed database master passwords stored in Secrets Manager).

## Common mistakes

- **Applying without reading the plan.**
- **Changing resources by hand** after creating them with code (drift); the next `apply` may undo or fight your change.
- **State files on laptops or in Git.**
- **One huge configuration for everything**, where a small change risks the whole company. Split by environment and component.

## Try it

1. In the plan output, what do `+`, `~`, `-` and `-/+` mean? Which one should make you stop and think on a database?
2. Add a resource to the example that blocks all public access to the bucket (hint: `aws_s3_bucket_public_access_block` with four settings set to `true`).

Possible answers: 1. Create, update in place, destroy, destroy and re-create (replace). Be very careful with `-` and `-/+` on databases or anything with data. 2.

```hcl
resource "aws_s3_bucket_public_access_block" "uploads" {
  bucket                  = aws_s3_bucket.uploads.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
```

## Summary

- IaC makes infrastructure repeatable, reviewable, documented and recoverable.
- Terraform/OpenTofu: init, fmt, validate, plan, apply, destroy; always read the plan.
- Store state remotely, locked and encrypted; keep secrets out of code and state where possible.
- Avoid manual drift; split configurations sensibly.

## Key terms

- **Infrastructure as code (IaC):** Defining infrastructure in versioned configuration files.
- **Declarative:** Describing the desired end state rather than the steps.
- **Plan / apply:** Previewing and then making infrastructure changes.
- **State file:** Terraform's record of the resources it manages.
- **Drift:** Differences between the code and the real infrastructure.
