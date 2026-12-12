---
title: Importing and refactoring
module: 4
position: 3
minutes: 30
objectives:
  - Bring existing resources under Terraform with import blocks
  - Generate starting configuration for imported resources
  - Rename and move resources with moved blocks without destroying them
  - Stop managing resources safely with removed blocks
skills: [iac-delivery, terraform-state-modules]
sources:
  - title: "Terraform documentation: Import"
    url: https://developer.hashicorp.com/terraform/language/import
  - title: "Terraform documentation: Refactoring with moved blocks"
    url: https://developer.hashicorp.com/terraform/language/modules/develop/refactoring
  - title: "Terraform documentation: Removing resources"
    url: https://developer.hashicorp.com/terraform/language/resources/syntax#removing-resources
---

## Why this matters

Most organisations already have infrastructure built by hand. You can't delete it and start again; you need to bring it under code without downtime. And as code grows, you'll rename things and reorganise modules, which must not destroy production resources.

## Importing with import blocks

Since Terraform 1.5, imports are declared in code (reviewable, plannable):

```hcl
import {
  to = aws_s3_bucket.legacy_reports
  id = "company-reports-2019"            # the real bucket name
}

resource "aws_s3_bucket" "legacy_reports" {
  bucket = "company-reports-2019"
}
```

`terraform plan` shows `1 to import`; after `apply`, the bucket is in state. The ID format depends on the resource type (name, ARN, or an ID like `vpc-0abc...`); each resource's documentation has an "Import" section.

**Generate configuration** instead of writing it by hand:

```bash
terraform plan -generate-config-out=generated.tf
```

Terraform writes resource blocks with all current attributes. Clean them up (remove defaults and computed attributes, use variables and references), then plan until it shows **no changes** other than the import. That "no changes" plan proves your code matches reality.

You can import many resources with `for_each` in import blocks, and tools like **Terraformer** or cloud-specific exporters can produce a first draft for whole accounts. Always review the result.

After a successful import, the `import` blocks can be removed (or kept as documentation; they do nothing once imported).

## A safe import process

1. Inventory: what exists, who owns it, which is critical.
2. Import one layer at a time (network first, then data, then apps).
3. Plan must show **no changes** to the imported resources before merging.
4. Add `prevent_destroy` or deletion protection to important resources.
5. Lock down console changes afterwards, or drift returns.

## Refactoring with moved blocks

Renaming a resource in code looks like "delete the old, create the new" to Terraform. A `moved` block tells it they're the same object:

```hcl
# renamed aws_instance.server to aws_instance.web
moved {
  from = aws_instance.server
  to   = aws_instance.web
}

# moved into a module
moved {
  from = aws_s3_bucket.site
  to   = module.static_site.aws_s3_bucket.site
}

# count -> for_each
moved {
  from = aws_iam_user.this[0]
  to   = aws_iam_user.this["alice"]
}
```

The plan then shows "has moved to" instead of destroy and create. Keep `moved` blocks in released modules for a while, so every user's state gets updated when they upgrade.

## Removing from management

```hcl
removed {
  from = aws_s3_bucket.handed_over
  lifecycle {
    destroy = false          # forget it, keep the real bucket
  }
}
```

This replaces `terraform state rm` with a reviewable change.

## Common mistakes

- **Importing and immediately applying** a plan that changes the imported resource (for example removing tags or rules you didn't write in code).
- **Renaming without `moved`**, so the plan replaces production resources.
- **Importing everything at once** into one huge state.
- **Leaving console access unchanged**, so people keep making manual changes.

## Try it

1. You imported a security group; the plan shows it will remove two ingress rules. What does that mean and what do you do?
2. You refactor three resources into a new module `network`. What do you add so nothing is destroyed?

Possible answers: 1. The real security group has two rules your code doesn't describe; applying would delete them and may break access. Add those rules to the code (or generate config), plan again until there are no changes, then decide separately whether to remove them. 2. Three `moved` blocks, each from the old address (for example `aws_vpc.main`) to the new one (`module.network.aws_vpc.main`), then check the plan shows only moves.

## Summary

- `import` blocks bring existing resources under code; `-generate-config-out` drafts the configuration.
- Plan until imported resources show no changes; import layer by layer.
- `moved` blocks rename or reorganise without destroying; `removed` blocks stop management without deleting.

## Key terms

- **Import:** Adding an existing resource to Terraform state.
- **Generated configuration:** Resource blocks written by Terraform from real resources.
- **moved block:** Records that a resource's address changed.
- **removed block:** Stops managing a resource, optionally without destroying it.
