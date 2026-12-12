---
title: Least privilege and privileged access
module: 2
position: 2
minutes: 30
objectives:
  - Reduce permissions systematically using access analysis tools
  - Protect human access with federation, MFA and just-in-time elevation
  - Secure root accounts and break-glass access
  - Detect and remove risky permissions and external access
skills: [cloud-identity-security]
sources:
  - title: "AWS IAM Access Analyzer"
    url: https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html
  - title: "Microsoft Entra Privileged Identity Management"
    url: https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-configure
  - title: "Google Cloud: Role recommendations (IAM Recommender)"
    url: https://cloud.google.com/policy-intelligence/docs/role-recommendations-overview
---

## Why this matters

Permissions grow over time: someone needs access "just for this project", a role gets `AdministratorAccess` to fix an urgent problem, and nobody removes it. Studies by cloud providers consistently find that identities use only a small fraction of the permissions they hold. Every unused permission is a gift to an attacker who steals that identity.

## Least privilege in practice

Least privilege isn't writing perfect policies on day one; it's a **process**:

1. **Start from managed or template roles** close to the job (read-only, developer for one account, database admin).
2. **Observe** what's actually used: AWS IAM Access Analyzer policy generation from CloudTrail and "last accessed" information, Azure access reviews and PIM reports, Google IAM Recommender.
3. **Reduce:** replace broad policies with generated, scoped ones; remove unused roles, users and keys (for example unused for 90 days).
4. **Guard:** SCPs and permission boundaries cap what anyone can ever get, so mistakes stay contained.
5. **Review** regularly (quarterly access reviews by managers and resource owners).

**Access Analyzer** also finds **external access**: buckets, keys, roles and queues shared with other accounts or the public, and validates policies against best practices before deployment.

## Human access

- **Federation:** people sign in through the corporate identity provider (Entra ID, Google Workspace, Okta) to IAM Identity Center / Azure / Google Cloud, never as local IAM users with passwords and keys.
- **Phishing-resistant MFA** (FIDO2 security keys, passkeys) for everyone, required for administrators.
- **Roles per job and account**: developers read-only in production, write in development; separate admin roles.
- **Just-in-time (JIT) access:** administrators request elevated roles for a limited time with approval and justification (Azure PIM, AWS temporary elevated access, Google Privileged Access Manager); every elevation logged.
- **Short sessions** for privileged roles (1 hour), longer for read-only.
- **Separate admin accounts/identities** from everyday email and browsing identities where possible.

## Root and break-glass

- **Root (AWS) / Global Administrator (Entra) / Organisation Admin (Google)**: hardware-key MFA, no access keys, credentials stored securely, used only for tasks that require them; alerts on every root login.
- With AWS Organizations, **centralised root access management** lets you remove root credentials from member accounts entirely.
- **Break-glass accounts:** a small number of emergency admin identities that don't depend on the normal identity provider (in case it fails), with strong credentials kept offline, monitored and tested periodically.

## Risky permission patterns to hunt for

- Wildcards: `"Action": "*"`, `"iam:*"`, `"s3:*"` on `"Resource": "*"`.
- Privilege escalation permissions: `iam:PassRole` without resource limits, `iam:CreatePolicyVersion`, `iam:AttachRolePolicy`, `iam:UpdateAssumeRolePolicy`, `lambda:UpdateFunctionCode` on privileged functions.
- Trust policies allowing broad external principals or missing `ExternalId` for third parties.
- Long-lived access keys, especially old ones and those attached to powerful identities.
- Inactive users and roles.

Open-source tools (Prowler, PMapper, Cloudsplaining) and CNAPP platforms map escalation paths.

## Common mistakes

- **Granting admin "temporarily"** and never removing it.
- **IAM users with console passwords and keys** instead of federation.
- **No MFA on root or global admins.**
- **Break-glass accounts that nobody has tested** or monitors.

## Try it

1. A developer role has `AdministratorAccess` in production "because they deploy". What do you change?
2. How would you give a database administrator emergency write access to production at 2 a.m. without permanent admin rights?

Possible answers: 1. Deploy through the CI/CD pipeline's role (scoped to deployment actions) instead of people; give developers read-only (plus logs and metrics) in production and broader rights in dev; use Access Analyzer to generate the minimal policy the deployment actually needs; add a permission boundary. 2. Just-in-time elevation: the DBA requests a time-limited (for example 2 hours) production DB admin role through PIM or a similar workflow, with justification and on-call approval (or self-approval with mandatory alerting for emergencies), MFA at activation, and full logging; the role expires automatically.

## Summary

- Least privilege is a cycle: start narrow, observe usage, reduce, guard with boundaries and SCPs, review.
- Access analysis tools generate policies from activity and find unused and external access.
- People use federation, phishing-resistant MFA, role-per-job and just-in-time elevation with short sessions.
- Lock down root and global admin; keep tested, monitored break-glass accounts; hunt for escalation paths and old keys.

## Key terms

- **Least privilege:** Only the permissions needed for the task.
- **Federation:** Signing in with an external identity provider.
- **Just-in-time access:** Time-limited elevation on request.
- **Break-glass account:** An emergency access identity for when normal access fails.
- **External access:** Resources shared with principals outside your account or organisation.
- **Access review:** Periodic confirmation that access is still needed.
