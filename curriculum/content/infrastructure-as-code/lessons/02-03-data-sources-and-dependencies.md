---
title: Data sources and dependencies
module: 2
position: 3
minutes: 30
objectives:
  - Read existing information with data sources
  - Explain implicit and explicit dependencies and the dependency graph
  - Protect and control resources with lifecycle rules
  - Add preconditions and postconditions
skills: [infrastructure-as-code]
sources:
  - title: "Terraform documentation: Data sources"
    url: https://developer.hashicorp.com/terraform/language/data-sources
  - title: "Terraform documentation: The lifecycle meta-argument"
    url: https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle
  - title: "Terraform documentation: Custom conditions"
    url: https://developer.hashicorp.com/terraform/language/expressions/custom-conditions
---

## Why this matters

Your configuration rarely lives alone: it needs the latest Ubuntu image ID, the account you're in, or a network another team manages. And Terraform must create things in the right order and never casually delete the production database. Data sources, dependencies and lifecycle rules handle all three.

## Data sources: reading, not managing

A `data` block **reads** information; Terraform never creates or deletes it.

```hcl
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]            # Canonical, the publisher of Ubuntu
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
}

data "aws_caller_identity" "current" {}
data "aws_availability_zones" "available" { state = "available" }

resource "aws_instance" "web" {
  ami               = data.aws_ami.ubuntu.id
  instance_type     = "t3.micro"
  availability_zone = data.aws_availability_zones.available.names[0]
}

output "account_id" { value = data.aws_caller_identity.current.account_id }
```

Typical uses: image IDs, availability zones, an existing VPC or DNS zone by name or tag, IAM policy documents (`aws_iam_policy_document`), and outputs of another configuration's state (`terraform_remote_state`, though passing values explicitly or reading by tag is often cleaner).

Note: `most_recent = true` means a new image can appear later and cause a server **replacement** on the next apply. For production, pin the image ID or add `ignore_changes` (below).

## The dependency graph

Terraform builds a graph of everything and creates independent resources **in parallel**, dependent ones in order.

- **Implicit dependencies** come from references: `subnet_id = aws_subnet.public.id` means the subnet is created first and destroyed last. This is the normal way.
- **Explicit dependencies** with `depends_on` are for hidden relationships Terraform can't see from references, for example a server that needs an IAM policy attached before its startup script calls an API:

```hcl
resource "aws_instance" "app" {
  # ...
  depends_on = [aws_iam_role_policy_attachment.app_s3]
}
```

Use `depends_on` rarely; it makes plans more conservative. `terraform graph` outputs the graph in DOT format if you want to visualise it.

## lifecycle rules

```hcl
resource "aws_db_instance" "main" {
  # ...
  lifecycle {
    prevent_destroy = true                   # any plan that would destroy this fails
  }
}

resource "aws_instance" "web" {
  # ...
  lifecycle {
    create_before_destroy = true             # new one up before the old one goes (less downtime)
    ignore_changes        = [ami, tags["LastPatched"]]   # don't fight changes made elsewhere
  }
}

resource "aws_instance" "app" {
  # ...
  lifecycle {
    replace_triggered_by = [terraform_data.app_version]   # replace when the version changes
  }
}
```

| Rule | Use for |
| --- | --- |
| `prevent_destroy` | Databases, storage with data, DNS zones |
| `create_before_destroy` | Servers or certificates behind a load balancer |
| `ignore_changes` | Attributes changed by other systems (autoscaling sizes, patching tags) |
| `replace_triggered_by` | Forcing a replacement when something else changes |

`prevent_destroy` only protects while the block is in the code: deleting the whole resource block still destroys it. Also enable the provider's own deletion protection (for example `deletion_protection = true` on databases).

## Preconditions and postconditions

Check assumptions and fail with a clear message:

```hcl
resource "aws_instance" "web" {
  ami           = data.aws_ami.ubuntu.id
  instance_type = var.instance_type

  lifecycle {
    precondition {
      condition     = data.aws_ami.ubuntu.architecture == "x86_64"
      error_message = "The selected image must be x86_64 for this instance type."
    }
    postcondition {
      condition     = self.public_ip != ""
      error_message = "The web server must have a public IP."
    }
  }
}
```

`check` blocks (Terraform 1.5+) run assertions that warn without blocking, for example that a website returns HTTP 200 after apply.

## Common mistakes

- **Using `depends_on` everywhere** instead of references.
- **Relying on `prevent_destroy` alone** for critical data.
- **`ignore_changes = all`**, which hides real drift.
- **Unpinned "latest image" lookups** that replace production servers unexpectedly.

## Try it

1. You need the ID of a VPC that the network team created and tagged `Name = shared-vpc`. Resource or data source?
2. An apply plans to replace all servers because a new Ubuntu image was published. Give two ways to prevent that.

Possible answers: 1. A data source (`data "aws_vpc" "shared" { tags = { Name = "shared-vpc" } }`), because you read it but don't own it. 2. Pin the AMI ID in a variable and update it deliberately, or add `lifecycle { ignore_changes = [ami] }` and roll out new images through a controlled process (for example new instances with `create_before_destroy`).

## Summary

- Data sources read existing information; resources manage things.
- References create implicit dependencies; `depends_on` is for hidden ones.
- `lifecycle` rules protect (`prevent_destroy`), reduce downtime (`create_before_destroy`), ignore external changes, or force replacements.
- Preconditions, postconditions and `check` blocks make assumptions explicit.

## Key terms

- **Data source:** A read-only lookup of existing information.
- **Dependency graph:** Terraform's ordering of resources based on references.
- **depends_on:** An explicit dependency.
- **lifecycle:** A block that changes how Terraform creates, updates and destroys a resource.
- **Precondition / postcondition:** Checks that must hold before or after a resource is planned or applied.
