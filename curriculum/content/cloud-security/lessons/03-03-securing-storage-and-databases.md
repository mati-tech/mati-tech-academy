---
title: Securing storage and databases
module: 3
position: 3
minutes: 30
objectives:
  - Prevent public exposure of object storage and databases
  - Control and audit access to stored data
  - Discover sensitive data and protect backups
skills: [cloud-security-posture]
sources:
  - title: "Amazon S3: Blocking public access"
    url: https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html
  - title: "Amazon Macie"
    url: https://docs.aws.amazon.com/macie/latest/user/what-is-macie.html
  - title: "Azure Storage security recommendations"
    url: https://learn.microsoft.com/en-us/azure/storage/blobs/security-recommendations
---

## Why this matters

Exposed storage is the classic cloud data leak: patient records, voter rolls, ID scans and backups found by researchers (or criminals) scanning for open buckets and databases. Most of these leaks are configuration mistakes that a few account-wide settings would have prevented.

## Object storage

- **Block public access at the account/organisation level** (S3 Block Public Access, Azure "allow blob anonymous access" disabled, Google "public access prevention" enforced as an organisation policy). Exceptions only for deliberately public content, ideally in a separate account served via a CDN with origin access control.
- **Disable ACLs** (S3 Object Ownership: bucket owner enforced) and manage access with policies.
- **Bucket policies** that require TLS, restrict to your organisation (`aws:PrincipalOrgID`) or VPC endpoints (`aws:SourceVpce`), and deny unencrypted uploads.
- **Pre-signed URLs / SAS tokens** for temporary access, with short expiry and minimal permissions (Azure: prefer user-delegation SAS; avoid account keys).
- **Versioning and object lock** for important data; MFA delete or equivalent protections.
- **Access logs** (S3 server access logs or CloudTrail data events, Azure storage logs) for sensitive buckets.

## Databases

- **No public endpoints**: place in isolated subnets; access via private networking only.
- **Strong authentication**: IAM/Entra database authentication where available; otherwise unique users per application with least privilege (not the master user), passwords in a secrets manager.
- **TLS required** for connections.
- **Encryption at rest** with customer-managed keys for sensitive data.
- **Audit logging** of logins and sensitive queries (pgaudit, SQL auditing), sent to central logs.
- **Patching** handled by the managed service; choose maintenance windows; upgrade before end of support.
- Self-hosted databases (Elasticsearch, MongoDB, Redis on VMs): the same rules, plus authentication enabled (many historic leaks were databases running with no password on public IPs).

## Discovering sensitive data

You can't protect data you don't know about. Tools scan storage for personal and financial data:

- **Amazon Macie** (S3), **Microsoft Purview** (Azure and more), **Google Sensitive Data Protection** (Cloud Storage, BigQuery).
- They find national ID numbers, card numbers, passport numbers, health terms and credentials in files, and report which buckets hold them and whether they're exposed.
- Combine with **data classification tags** so policies and monitoring follow sensitivity.

## Snapshots and backups

Attackers like snapshots: sharing a database or disk snapshot with their own account copies all the data quietly.

- Alert on snapshot **sharing** (especially public or with unknown accounts) and block public sharing with guardrails.
- Encrypt snapshots with customer-managed keys (shared snapshots then need key access too).
- Backups in a separate, locked-down account with immutability (see the DR lesson in Cloud Architecture).

## Data loss prevention mindset

- Minimise copies of sensitive data (no production data in test environments; use synthetic or masked data).
- Delete data when retention ends.
- Monitor for large or unusual downloads (GuardDuty S3 protection, Defender for Storage anomalies).

## Common mistakes

- **Bucket made public "temporarily"** for a partner.
- **Databases with public IPs and default or no passwords.**
- **Production data copied to test environments.**
- **Snapshot sharing nobody monitors.**

## Try it

1. A partner needs to download monthly reports from your bucket. How do you give access without making it public?
2. A researcher reports your Elasticsearch cluster with citizen data is reachable without a password. What are your immediate and follow-up actions?

Possible answers: 1. Generate short-lived pre-signed URLs per report and send them, or grant the partner's AWS account role access through a bucket policy limited to that prefix (with their identity and conditions); keep account-level block public access on. 2. Immediately restrict network access (security group/firewall to private only) and enable authentication; preserve logs; investigate access logs for who accessed what and when; treat as a data breach (notify according to law and policy, inform affected people where required); then fix root causes: deploy in private subnets via IaC, posture scanning for exposed services, guardrails, and data minimisation.

## Summary

- Block public storage access organisation-wide; disable ACLs; use restrictive bucket policies and short-lived temporary access.
- Databases: private only, strong per-app authentication, TLS, encryption, audit logs.
- Discover sensitive data with Macie, Purview or Sensitive Data Protection and classify it.
- Watch snapshots and backups; minimise copies; monitor unusual access.

## Key terms

- **Block public access:** Account-level settings preventing public storage access.
- **Pre-signed URL / SAS token:** Temporary, scoped access to an object.
- **Data discovery:** Automatically finding sensitive data in storage.
- **Snapshot sharing:** Granting another account access to a disk or database snapshot.
- **Data loss prevention (DLP):** Controls preventing unauthorised data leaving an organisation.
