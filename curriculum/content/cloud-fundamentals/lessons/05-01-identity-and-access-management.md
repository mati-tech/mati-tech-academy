---
title: Identity and access management
module: 5
position: 1
minutes: 30
objectives:
  - Explain users, groups, roles and policies
  - Write a least-privilege policy for an application
  - Use roles and short-lived credentials instead of long-lived keys
  - Protect human access with SSO and MFA
skills: [cloud-networking-security]
sources:
  - title: "AWS IAM User Guide: Security best practices"
    url: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html
  - title: "AWS IAM: Policies and permissions"
    url: https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html
  - title: "Microsoft Learn: Azure role-based access control"
    url: https://learn.microsoft.com/en-us/azure/role-based-access-control/overview
---

## Why this matters

In the cloud, **identity is the new perimeter**: anyone with valid credentials and enough permissions can do anything the API allows, from anywhere in the world. Leaked access keys in public code repositories are found by automated scanners within minutes and used for crypto-mining or data theft. Good identity and access management (IAM) is the most important security control you have.

## Who and what

- **Users:** identities for people (ideally managed centrally through single sign-on, SSO, with your company directory).
- **Groups:** collections of users that get the same permissions ("developers", "billing").
- **Roles:** identities that people or **services** take on temporarily, receiving **short-lived credentials**. A VM, container or function runs with a role.
- **Policies:** documents that say which **actions** on which **resources** are allowed or denied.

Azure and Google Cloud use similar ideas with different names: role assignments on scopes, managed identities, service accounts.

## Reading a policy

An AWS policy allowing an app to read and write objects in one bucket only:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadWriteUploads",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::shop-uploads-prod/*"
    },
    {
      "Sid": "ListUploads",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::shop-uploads-prod"
    }
  ]
}
```

- `Effect` is `Allow` or `Deny`; everything not allowed is denied, and an explicit `Deny` beats any `Allow`.
- `Action` names API operations; `Resource` names specific resources by their ARN (Amazon Resource Name). Object actions apply to `bucket/*`; listing applies to the bucket itself.
- **Conditions** can add requirements, such as "only with MFA" or "only from this VPC endpoint".

Compare this with `"Action": "s3:*", "Resource": "*"`: full control of every bucket in the account. Wildcards like that are the most common IAM mistake.

## Least privilege in practice

1. Start from what the workload needs, not from "admin".
2. Use provider-managed policies for common job functions (read-only, billing) and write narrow custom ones for applications.
3. Use tools that show unused permissions (such as IAM Access Analyzer or last-accessed information) and remove them.
4. Separate environments: production in its own account (or subscription/project), so a development mistake can't touch it.

## Credentials: roles, not keys

- Give **workloads roles**: an EC2 instance profile, a Lambda execution role, a container task role. The SDK picks up temporary credentials automatically; there's nothing to leak in code.
- For **CI/CD**, use **OIDC federation** (for example GitHub Actions assuming a role) instead of storing access keys as secrets.
- For **people**, use SSO with MFA and roles; avoid long-lived access keys on laptops.
- If access keys are unavoidable, rotate them, scope them narrowly, and never commit them. Turn on secret scanning in your repositories.

If a key leaks: **deactivate it immediately**, check the audit log for what it did (lesson 5.2), remove anything it created, and rotate other secrets it could have read.

## Common mistakes

- **`*` actions on `*` resources** for applications.
- **Access keys in code**, `.env` files in Git, or container images.
- **Shared admin accounts** without MFA.
- **One account for everything**, so test scripts can delete production.

## Try it

A Lambda function reads messages from one queue (`orders-queue`) and writes items to one DynamoDB table (`orders`). Describe the role's permissions in words, and say what you would NOT give it.

Possible answer: allow receiving and deleting messages (and reading queue attributes) on `orders-queue` only; allow `PutItem` (and maybe `UpdateItem`) on the `orders` table only; allow writing its own logs. Don't give it access to other queues or tables, any delete-table or admin actions, IAM permissions, or wildcards on all resources.

## Summary

- Users and groups for people (via SSO), roles for workloads and temporary access, policies for permissions.
- Everything is denied unless allowed; explicit deny wins; avoid wildcards.
- Prefer roles and short-lived credentials (instance roles, OIDC for CI) over access keys.
- Separate accounts per environment; MFA for all humans; react fast to leaked keys.

## Key terms

- **IAM:** Identity and access management.
- **Role:** An identity assumed temporarily, with short-lived credentials.
- **Policy:** A document of allowed or denied actions on resources.
- **Least privilege:** Granting only the permissions needed.
- **ARN:** Amazon Resource Name, a unique identifier for an AWS resource.
- **OIDC federation:** Letting an external identity (such as a CI job) assume a cloud role without stored keys.
