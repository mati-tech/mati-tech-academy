---
title: Testing and CI/CD for infrastructure
module: 6
position: 1
minutes: 35
objectives:
  - Build a testing pyramid for infrastructure code
  - Write tests with terraform test
  - Run checks and plans automatically on pull requests
  - Apply from a pipeline with approvals
skills: [iac-delivery]
sources:
  - title: "Terraform documentation: Tests"
    url: https://developer.hashicorp.com/terraform/language/tests
  - title: "HashiCorp tutorial: Automate Terraform with GitHub Actions"
    url: https://developer.hashicorp.com/terraform/tutorials/automation/github-actions
  - title: "GitHub Docs: Using environments for deployment"
    url: https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment
---

## Why this matters

An infrastructure mistake can take down every service at once, or open a database to the internet. Automated checks catch most problems in seconds, a posted plan lets reviewers see the real effect of a change, and applying only from a pipeline means production changes are always reviewed and recorded.

## The testing pyramid for IaC

| Level | Tools | Speed | Catches |
| --- | --- | --- | --- |
| Format and syntax | `terraform fmt -check`, `terraform validate`, `ansible-lint` | seconds | Typos, invalid references |
| Lint and security | TFLint, Checkov, Trivy | seconds | Bad values, insecure settings |
| Policy on the plan | Conftest/OPA, Sentinel | seconds–minutes | Organisation rules |
| Unit-style tests | `terraform test` with `command = plan`, mocked providers | seconds–minutes | Module logic: names, counts, conditions |
| Integration tests | `terraform test` with `command = apply`, Terratest, Molecule | minutes | Real resources work and connect |
| Plan review | `terraform plan` in the PR | minutes | The actual effect on an environment |

## terraform test

Test files (`*.tftest.hcl`, usually in `tests/`) run plans or applies with given variables and check assertions:

```hcl
# tests/static_site.tftest.hcl
variables {
  name = "unit-test"
}

run "bucket_name_uses_prefix" {
  command = plan

  assert {
    condition     = aws_s3_bucket.site.bucket == "unit-test-site"
    error_message = "Bucket name must be <name>-site."
  }
}

run "public_access_is_blocked" {
  command = plan

  assert {
    condition     = aws_s3_bucket_public_access_block.site.restrict_public_buckets == true
    error_message = "Public access must be blocked."
  }
}

run "rejects_empty_name" {
  command = plan
  variables { name = "" }
  expect_failures = [var.name]          # requires a validation block on var.name
}
```

```bash
terraform test
```

With `command = apply`, Terraform creates real resources in a test account, runs the assertions and destroys them afterwards. `mock_provider` blocks let plan tests run without cloud credentials. For deeper checks (an HTTP endpoint responds), Terratest (Go) or a `check` block can call the deployed service.

## A pull-request pipeline

```yaml
# .github/workflows/terraform.yml
name: terraform
on:
  pull_request:
    paths: ["infra/**"]
  push:
    branches: [main]
    paths: ["infra/**"]

permissions:
  id-token: write
  contents: read
  pull-requests: write

jobs:
  plan:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: infra/envs/prod
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: "1.13.0"
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/terraform-plan
          aws-region: eu-central-1
      - run: terraform fmt -check -recursive ../..
      - run: terraform init -input=false
      - run: terraform validate
      - run: terraform plan -input=false -out=tfplan
      - run: terraform show -no-color tfplan > plan.txt
      - uses: actions/upload-artifact@v4
        with:
          name: tfplan
          path: infra/envs/prod/tfplan

  apply:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    needs: plan
    runs-on: ubuntu-latest
    environment: production          # requires approval from named reviewers
    defaults:
      run:
        working-directory: infra/envs/prod
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: "1.13.0"
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/terraform-apply
          aws-region: eu-central-1
      - uses: actions/download-artifact@v4
        with:
          name: tfplan
          path: infra/envs/prod
      - run: terraform init -input=false
      - run: terraform apply -input=false tfplan
```

Key ideas:

- **Plan on every pull request**, and post the plan (or a summary) as a PR comment so reviewers see exactly what will change. Add the scanners and `terraform test` as steps.
- **Read-only role for plans, write role for apply**, both through OIDC.
- **Apply only from `main`**, after merge, gated by a GitHub **environment** with required reviewers. Apply the **saved plan**; if the state changed since the plan, Terraform refuses and you re-plan.
- **Concurrency:** one run per state at a time (`concurrency:` groups in GitHub Actions, plus state locking).

Tools such as **Atlantis**, **HCP Terraform**, Spacelift and env0 provide this workflow ready-made, including plan comments and policy checks.

## Ansible in the pipeline

`ansible-lint` and `--syntax-check` on every PR; Molecule tests for roles; `--check --diff` against staging; then the real run, in batches (`serial`) for production.

## Common mistakes

- **Applying from laptops** "just this once".
- **Plans that nobody reads** because they're huge; keep changes small and states split.
- **Apply jobs that re-plan** instead of applying the reviewed plan.
- **Tests that create real resources but don't clean up** after failures (use a dedicated test account and scheduled clean-up).

## Try it

1. Write a `run` block that checks that a module creates exactly 3 subnets when `subnet_count = 3`.
2. Why should the plan job and the apply job use different cloud roles?

Possible answers: 1. `run "three_subnets" { command = plan  variables { subnet_count = 3 }  assert { condition = length(aws_subnet.this) == 3  error_message = "Expected 3 subnets." } }` (on separate lines). 2. Plans run for every pull request, including from branches anyone can push, so they should only be able to read; the write role is available only to the approved apply job on `main`, limiting the damage from a malicious or mistaken PR.

## Summary

- Layer your checks: fmt/validate, lint and security scans, policy, `terraform test`, integration tests, and human review of the plan.
- Plan on pull requests with a read-only role; apply the saved plan from `main` with a write role and approval.
- Ready-made tools (Atlantis, HCP Terraform and others) implement the same workflow.

## Key terms

- **terraform test:** Terraform's built-in testing framework using `.tftest.hcl` files.
- **Integration test:** A test that creates real resources and checks they work.
- **Plan artifact:** A saved plan file passed from the plan job to the apply job.
- **Deployment environment (GitHub):** A target with protection rules such as required reviewers.
- **Atlantis:** A tool that runs Terraform plans and applies from pull-request comments.
