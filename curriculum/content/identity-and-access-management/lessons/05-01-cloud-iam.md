---
title: Cloud IAM
module: 5
position: 1
minutes: 30
objectives:
  - Read and write AWS IAM policies
  - Explain how cloud policy evaluation works
  - Compare cloud IAM across providers
skills: [access-control-design]
sources:
  - title: "AWS: IAM JSON policy reference"
    url: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies.html
  - title: "AWS: Policy evaluation logic"
    url: https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html
  - title: "Azure RBAC overview"
    url: https://learn.microsoft.com/en-us/azure/role-based-access-control/overview
  - title: "Google Cloud IAM overview"
    url: https://cloud.google.com/iam/docs/overview
---

## Why this matters

In the cloud, IAM **is** the firewall: a single over-broad policy can expose every storage bucket or let anyone with a leaked key delete production. Many cloud breaches come from misconfigured permissions rather than software bugs. Reading and writing policies precisely is a core cloud skill.

## AWS IAM building blocks

- **Users** (long-lived, avoid for people; use SSO), **groups**, and **roles** (identities assumed temporarily by people, services or other accounts).
- **Policies** are JSON documents attached to identities (**identity-based**) or to resources such as S3 buckets (**resource-based**).
- Organisation-wide guardrails: **service control policies (SCPs)** and **permission boundaries** cap what policies can grant.

A policy statement has an **Effect** (Allow or Deny), **Actions**, **Resources** and optional **Conditions**:

```text
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"],
     "Resource": "arn:aws:s3:::shop-invoices/*"},
    {"Effect": "Deny", "Action": "s3:*", "Resource": "*",
     "Condition": {"Bool": {"aws:SecureTransport": "false"}}}
  ]
}
```

## Evaluation logic

For a request within one account, AWS evaluates all applicable policies:

1. By default, everything is **implicitly denied**.
2. An **explicit Deny** in any applicable policy wins, always.
3. Otherwise, an **Allow** grants access, provided no SCP or permission boundary blocks it.

```python
from fnmatch import fnmatchcase

policy = [
    {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": ["arn:aws:s3:::shop-invoices/*"]},
    {"Effect": "Allow", "Action": ["s3:List*"], "Resource": ["arn:aws:s3:::shop-*"]},
    {"Effect": "Deny", "Action": ["s3:*"], "Resource": ["*"], "Condition": {"aws:SecureTransport": False}},
    {"Effect": "Deny", "Action": ["s3:DeleteObject"], "Resource": ["*"]},
]

def matches(stmt, action, resource, ctx):
    if not any(fnmatchcase(action, a) for a in stmt["Action"]): return False
    if not any(fnmatchcase(resource, r) for r in stmt["Resource"]): return False
    return all(ctx.get(k) == v for k, v in stmt.get("Condition", {}).items())

def evaluate(action, resource, ctx):
    hits = [s for s in policy if matches(s, action, resource, ctx)]
    if any(s["Effect"] == "Deny" for s in hits): return "explicit DENY"
    if any(s["Effect"] == "Allow" for s in hits): return "ALLOW"
    return "implicit deny"

tls = {"aws:SecureTransport": True}
for action, res, ctx in [
    ("s3:GetObject", "arn:aws:s3:::shop-invoices/2026/12/inv-1042.pdf", tls),
    ("s3:GetObject", "arn:aws:s3:::shop-invoices/2026/12/inv-1042.pdf", {"aws:SecureTransport": False}),
    ("s3:DeleteObject", "arn:aws:s3:::shop-invoices/old.pdf", tls),
    ("s3:ListBucket", "arn:aws:s3:::shop-invoices", tls),
    ("s3:GetObject", "arn:aws:s3:::hr-salaries/2026.xlsx", tls),
]:
    print(f"{action:16} {res.split(':::')[1]:40} tls={ctx['aws:SecureTransport']!s:5} -> {evaluate(action, res, ctx)}")
```

```text
s3:GetObject     shop-invoices/2026/12/inv-1042.pdf       tls=True  -> ALLOW
s3:GetObject     shop-invoices/2026/12/inv-1042.pdf       tls=False -> explicit DENY
s3:DeleteObject  shop-invoices/old.pdf                    tls=True  -> explicit DENY
s3:ListBucket    shop-invoices                            tls=True  -> ALLOW
s3:GetObject     hr-salaries/2026.xlsx                    tls=True  -> implicit deny
```

This is simplified (real AWS also has resource policies, sessions, cross-account rules and many condition operators), but the core rule is the same: **explicit deny > allow > implicit deny**. Use the AWS **IAM Policy Simulator** and **IAM Access Analyzer** to test real policies, and Access Analyzer's unused-access findings to trim them.

## Other clouds

| | AWS | Azure | Google Cloud |
|---|---|---|---|
| Model | JSON policies on identities and resources | RBAC role assignments at a scope | Role bindings in IAM policies on resources |
| Scope hierarchy | Organisation → OUs → accounts | Management groups → subscriptions → resource groups → resources | Organisation → folders → projects → resources |
| Temporary identities | Roles via STS | Managed identities | Service accounts, workload identity federation |
| Guardrails | SCPs, permission boundaries | Azure Policy, deny assignments | Organisation policies, deny policies |

In Azure and GCP, access granted at a higher scope is **inherited** by everything below, so an Owner role at subscription level covers every resource in it.

## Common mistakes

- **`"Action": "*", "Resource": "*"`** on application roles.
- **Long-lived access keys** for people instead of SSO with temporary credentials.
- **Using the AWS root account** for daily work, or without MFA.
- **Public bucket policies** (`"Principal": "*"`) by accident.
- **Granting at too high a scope** in Azure or GCP.

## Try it

Write a policy statement that lets an application read (but not write) objects only under `reports/` in the bucket `shop-data`.

Possible answer: `{"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::shop-data/reports/*"}`, attached to the application's role. If it also needs to list them, add `s3:ListBucket` on `arn:aws:s3:::shop-data` with a condition `"StringLike": {"s3:prefix": "reports/*"}`.

## Summary

- Cloud IAM controls everything; AWS uses JSON policies with Effect, Action, Resource and Condition.
- Evaluation: explicit deny beats allow, and anything not allowed is denied.
- Azure and GCP use role assignments inherited down a scope hierarchy; use temporary identities and guardrails everywhere.

## Key terms

- **IAM role:** An identity assumed temporarily to get credentials.
- **Identity-based policy:** A policy attached to a user, group or role.
- **Resource-based policy:** A policy attached to a resource, such as a bucket.
- **Explicit deny:** A Deny statement that overrides any Allow.
- **Service control policy (SCP):** An organisation-level limit on permissions.
- **Scope:** The level in a hierarchy where access is granted.
