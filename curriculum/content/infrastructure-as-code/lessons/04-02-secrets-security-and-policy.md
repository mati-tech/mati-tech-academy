---
title: Secrets, security and policy
module: 4
position: 2
minutes: 30
objectives:
  - Keep secrets out of code and minimise them in state
  - Give Terraform least-privilege, short-lived credentials
  - Scan configurations for security problems
  - Enforce rules with policy as code
skills: [infrastructure-as-code, iac-delivery]
sources:
  - title: "Terraform documentation: Sensitive data in state"
    url: https://developer.hashicorp.com/terraform/language/state/sensitive-data
  - title: "Terraform documentation: Ephemeral resources and write-only arguments"
    url: https://developer.hashicorp.com/terraform/language/manage-sensitive-data/ephemeral
  - title: "Checkov documentation"
    url: https://www.checkov.io/
  - title: "Open Policy Agent: Terraform"
    url: https://www.openpolicyagent.org/docs/latest/terraform/
---

## Why this matters

IaC concentrates power: one pipeline can create or delete everything. Leaked credentials, secrets in Git, or a public bucket created by a typo are among the most common causes of cloud breaches. Security has to be built into the code and the workflow.

## Secrets

**Never in code or Git:** passwords, API tokens, private keys, access keys. If one is committed, assume it's leaked: **rotate it**, then clean the history.

Better options, from good to best:

1. **Pass at runtime** from a secret store: `TF_VAR_db_password` set by CI from its secret storage. The value still ends up in state if a resource stores it.
2. **Let the cloud generate and keep it**, so Terraform never sees it. For example, AWS RDS can manage the master password in Secrets Manager:

```hcl
resource "aws_db_instance" "main" {
  identifier                  = "academy-prod"
  engine                      = "postgres"
  instance_class              = "db.t4g.micro"
  allocated_storage           = 20
  username                    = "app_admin"
  manage_master_user_password = true          # stored and rotated in Secrets Manager
  storage_encrypted           = true
  deletion_protection         = true
  skip_final_snapshot         = false
  final_snapshot_identifier   = "academy-prod-final"
}
```

3. **Read secrets at apply time without storing them:** recent Terraform (1.10+) and OpenTofu support **ephemeral** values and resources, and write-only arguments (Terraform 1.11+) that are sent to the provider but never saved in state. Use them when your provider supports them.

Applications should read secrets at runtime from Secrets Manager, Key Vault, Vault or similar, not from values baked in by Terraform.

Because state may still contain secrets: encrypt it, restrict access, and enable versioning and access logging on the state bucket (lesson 3.1).

## Credentials for Terraform itself

- **No long-lived access keys** in CI. Use **OIDC**: GitHub Actions, GitLab and others can exchange a short-lived token for a cloud role (AWS `AssumeRoleWithWebIdentity`, Azure federated credentials, Google Workload Identity Federation).
- **Least privilege:** separate roles for plan (read-only) and apply (write), and per environment; production apply only from the main branch after approval.
- People use **SSO** with temporary credentials, not personal access keys.

```yaml
# GitHub Actions: get temporary AWS credentials with OIDC
permissions:
  id-token: write
  contents: read
steps:
  - uses: aws-actions/configure-aws-credentials@v4
    with:
      role-to-assume: arn:aws:iam::123456789012:role/terraform-plan
      aws-region: eu-central-1
```

## Secure by default in code

Common checks every resource should pass:

- Storage: encryption on, public access blocked, versioning for important data.
- Databases: not publicly accessible, encrypted, backups and deletion protection.
- Network: no `0.0.0.0/0` on admin ports (22, 3389, database ports).
- Logging: flow logs, audit logs (CloudTrail) on.
- IAM: no `"Action": "*"` with `"Resource": "*"`; prefer `aws_iam_policy_document` data sources for readable policies.

Put these defaults into your **modules** so users get them automatically.

## Scanning

Static analysis tools find problems before apply:

```bash
checkov -d .                  # hundreds of built-in checks for Terraform, Kubernetes, Dockerfiles...
trivy config .                # misconfiguration scanning (absorbed tfsec)
tflint                        # linting: invalid instance types, unused variables, provider rules
```

Run them in CI on every pull request (lesson 6.1). When a finding is accepted on purpose, suppress it **in code with a reason**, for example `# checkov:skip=CKV_AWS_20: public website bucket, reviewed by security`.

## Policy as code

For rules specific to your organisation ("only these regions", "every resource has an owner tag", "no instance bigger than xlarge in dev"), write policies that run against the **plan**:

```bash
terraform plan -out=tfplan
terraform show -json tfplan > plan.json
conftest test plan.json        # runs Open Policy Agent (Rego) policies
```

```rego
package main

deny contains msg if {
  rc := input.resource_changes[_]
  rc.type == "aws_s3_bucket"
  not rc.change.after.tags.owner
  msg := sprintf("%s must have an owner tag", [rc.address])
}
```

HCP Terraform offers Sentinel and OPA policies built in; cloud providers also enforce guardrails at the account level (AWS Service Control Policies, Azure Policy, Google Organization Policies).

## Common mistakes

- **Secrets in tfvars committed to Git**, or printed in CI logs.
- **One admin key used by everyone and every pipeline.**
- **Suppressing scanner findings without a reason.**
- **Relying only on code reviews** to catch insecure settings.

## Try it

1. A teammate committed an AWS access key in `terraform.tfvars` yesterday. What do you do, in order?
2. Write (in words) three checks you'd enforce on every pull request for a Terraform repository.

Possible answers: 1. Deactivate and rotate the key immediately; check CloudTrail for misuse; remove it from the repository and history (and from forks or caches); replace the approach with OIDC or a secret store; add a secret scanner (for example gitleaks) to pre-commit and CI. 2. `terraform fmt -check` and `validate`; security scanning (Checkov or Trivy) failing on high-severity findings; a policy check on the plan, such as required tags and allowed regions (plus a plan posted for human review).

## Summary

- Keep secrets out of code; let services generate and store them, or pass them at runtime; protect state.
- Use OIDC and least-privilege roles instead of long-lived keys.
- Build secure defaults into modules; scan with Checkov, Trivy and TFLint; enforce organisation rules with policy as code.

## Key terms

- **OIDC federation:** Exchanging a short-lived identity token for cloud credentials.
- **Least privilege:** Granting only the permissions needed.
- **Static analysis (IaC):** Checking configuration files for problems without applying them.
- **Policy as code:** Rules written as code and checked automatically.
- **Ephemeral value:** A value used during a run but never written to state or plan files.
