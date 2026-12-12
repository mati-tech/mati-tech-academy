---
title: Cloud IAM in depth
module: 2
position: 1
minutes: 40
objectives:
  - Read and write identity-based and resource-based IAM policies
  - Explain how policies are evaluated, including explicit deny and organisation guardrails
  - Use conditions to restrict access by network, MFA, tags and time
  - Compare IAM models across AWS, Azure and Google Cloud
skills: [cloud-identity-security]
sources:
  - title: "AWS IAM: Policy evaluation logic"
    url: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
  - title: "Azure RBAC: What is Azure role-based access control?"
    url: https://learn.microsoft.com/en-us/azure/role-based-access-control/overview
  - title: "Google Cloud IAM overview"
    url: https://cloud.google.com/iam/docs/overview
---

## Why this matters

IAM decides who can do what to which resource, and in the cloud that controls everything. Most serious cloud incidents involve IAM: a role that could read every bucket, a policy with `"*"`, a trust relationship allowing any account. You need to read policies fluently and know exactly how the platform evaluates them.

## The building blocks (AWS terms)

- **Principals:** users (avoid for people; use federation), **roles** (assumed temporarily by people, services or other accounts), and services.
- **Policies:** JSON documents with statements of `Effect`, `Action`, `Resource` and optional `Condition`.
  - **Identity-based** policies attach to users, groups or roles.
  - **Resource-based** policies attach to resources (S3 bucket policies, KMS key policies, SQS queue policies) and can grant access to other accounts.
  - **Trust policies** on roles say who may assume them.
  - **Guardrails:** Service Control Policies (organisation), **permission boundaries** (maximum permissions for a role), session policies.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadReportsBucket",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:ListBucket"],
      "Resource": ["arn:aws:s3:::mt-reports", "arn:aws:s3:::mt-reports/*"],
      "Condition": { "Bool": { "aws:SecureTransport": "true" } }
    },
    {
      "Sid": "NeverDeleteReports",
      "Effect": "Deny",
      "Action": "s3:DeleteObject*",
      "Resource": "arn:aws:s3:::mt-reports/*"
    }
  ]
}
```

## How a request is evaluated

1. By default, everything is **denied** (implicit deny).
2. An **explicit Deny** in any applicable policy wins over everything.
3. Organisation SCPs and permission boundaries must **allow** the action (they set the maximum).
4. Within the account, an identity-based **or** resource-based **Allow** grants access (cross-account access needs both sides to allow).

A simplified evaluator shows the logic:

```python
from fnmatch import fnmatch

def matches(patterns, value):
    patterns = patterns if isinstance(patterns, list) else [patterns]
    return any(fnmatch(value, p) for p in patterns)

def decide(action, resource, identity_policies, scp_allows=("*",), boundary=None):
    statements = [s for p in identity_policies for s in p]
    relevant = [s for s in statements if matches(s["Action"], action) and matches(s["Resource"], resource)]
    if any(s["Effect"] == "Deny" for s in relevant):
        return "DENY (explicit deny)"
    if not matches(list(scp_allows), action):
        return "DENY (not allowed by SCP)"
    if boundary is not None and not matches(boundary, action):
        return "DENY (outside permission boundary)"
    if any(s["Effect"] == "Allow" for s in relevant):
        return "ALLOW"
    return "DENY (implicit: nothing allows it)"

policy = [
    {"Effect": "Allow", "Action": ["s3:Get*", "s3:List*"], "Resource": "arn:aws:s3:::mt-reports*"},
    {"Effect": "Allow", "Action": "ec2:*", "Resource": "*"},
    {"Effect": "Deny",  "Action": "s3:DeleteObject*", "Resource": "arn:aws:s3:::mt-reports/*"},
]
checks = [
    ("s3:GetObject", "arn:aws:s3:::mt-reports/2026/march.pdf", {}),
    ("s3:DeleteObject", "arn:aws:s3:::mt-reports/2026/march.pdf", {}),
    ("s3:GetObject", "arn:aws:s3:::payroll/salaries.csv", {}),
    ("ec2:RunInstances", "*", {"scp_allows": ("s3:*", "ec2:Describe*")}),
    ("ec2:TerminateInstances", "*", {"boundary": ["ec2:Describe*", "ec2:Start*", "ec2:Stop*"]}),
    ("ec2:StopInstances", "*", {"boundary": ["ec2:Describe*", "ec2:Start*", "ec2:Stop*"]}),
]
for action, resource, extra in checks:
    print(f"{action:24s} {resource:42s} → {decide(action, resource, [policy], **extra)}")
```

```text
s3:GetObject             arn:aws:s3:::mt-reports/2026/march.pdf     → ALLOW
s3:DeleteObject          arn:aws:s3:::mt-reports/2026/march.pdf     → DENY (explicit deny)
s3:GetObject             arn:aws:s3:::payroll/salaries.csv          → DENY (implicit: nothing allows it)
ec2:RunInstances         *                                          → DENY (not allowed by SCP)
ec2:TerminateInstances   *                                          → DENY (outside permission boundary)
ec2:StopInstances        *                                          → ALLOW
```

(The real engine also evaluates conditions, resource policies, session policies and cross-account rules; use the IAM Policy Simulator or Access Analyzer to test real policies.)

## Conditions

Conditions make policies far more precise:

| Condition key | Use |
| --- | --- |
| `aws:MultiFactorAuthPresent` | Require MFA for sensitive actions |
| `aws:SourceIp`, `aws:SourceVpce`, `aws:SourceVpc` | Only from the corporate network or a VPC endpoint |
| `aws:PrincipalOrgID` | Only principals from your organisation (great in resource policies) |
| `aws:ResourceTag/…`, `aws:PrincipalTag/…` | Attribute-based access control: a team may manage only resources tagged with its team |
| `aws:RequestedRegion` | Region restrictions |
| `aws:SecureTransport` | Require TLS |

**Attribute-based access control (ABAC)** with tags scales better than writing a policy per team and resource.

## Azure and Google Cloud

- **Azure:** identities in **Microsoft Entra ID**; **RBAC role assignments** (role definition + principal + scope: management group, subscription, resource group, resource); deny assignments are rare; **Azure Policy** for configuration guardrails; **Privileged Identity Management** for just-in-time roles.
- **Google Cloud:** **principals** (users, groups, service accounts) get **roles** (sets of permissions) through **IAM policies** on resources, inherited down the hierarchy (organisation → folders → projects → resources); **deny policies** and **Organization Policies** as guardrails; **IAM Conditions** for attribute-based rules.

The ideas map across: principals, roles/permissions, scopes, inheritance, guardrails, conditions.

## Common mistakes

- **`"Action": "*"` and `"Resource": "*"`** in application roles.
- **Trust policies** allowing any principal in another account (`"AWS": "arn:aws:iam::123456789012:root"` without conditions such as `sts:ExternalId` for third parties).
- **Resource policies** granting `"Principal": "*"` (public).
- **Testing policies in production** by trial and error.

## Try it

1. Write a policy statement allowing a team to start and stop only EC2 instances tagged `team=data`.
2. A bucket policy allows `s3:GetObject` to `"Principal": "*"` with the condition `aws:PrincipalOrgID = o-abc123`. Who can read the objects?

Possible answers: 1. `{"Effect": "Allow", "Action": ["ec2:StartInstances", "ec2:StopInstances"], "Resource": "arn:aws:ec2:*:*:instance/*", "Condition": {"StringEquals": {"aws:ResourceTag/team": "data"}}}`. 2. Only principals (users and roles) belonging to accounts in organisation `o-abc123`, and only if their own identity policies (and SCPs) also allow it when they're in other accounts; nobody outside the organisation.

## Summary

- AWS IAM uses identity-based, resource-based and trust policies, with SCPs and permission boundaries as guardrails.
- Evaluation: implicit deny by default, explicit deny always wins, guardrails cap permissions, an allow grants within those limits.
- Conditions (MFA, network, organisation, tags, region, TLS) make policies precise; ABAC scales with tags.
- Azure RBAC and Google Cloud IAM follow the same principles with role assignments on scopes.

## Key terms

- **Principal:** An identity that can make requests.
- **Role:** An identity with permissions that others assume temporarily.
- **Explicit deny:** A deny statement that overrides any allow.
- **Permission boundary:** The maximum permissions a role can have.
- **Resource-based policy:** A policy attached to a resource defining who can access it.
- **ABAC:** Attribute-based access control using tags.
