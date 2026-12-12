---
title: Workload identities and secrets
module: 2
position: 3
minutes: 30
objectives:
  - Give workloads cloud identities instead of access keys
  - Use federation for workloads outside the cloud such as CI and on-premises servers
  - Store, rotate and audit secrets with a secrets manager
  - Detect and respond to leaked secrets
skills: [cloud-identity-security]
sources:
  - title: "AWS: IAM roles for EC2, Lambda and EKS Pod Identity"
    url: https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html
  - title: "Microsoft Entra Workload ID"
    url: https://learn.microsoft.com/en-us/entra/workload-id/workload-identities-overview
  - title: "Google Cloud: Workload Identity Federation"
    url: https://cloud.google.com/iam/docs/workload-identity-federation
  - title: "AWS Secrets Manager: Rotation"
    url: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html
---

## Why this matters

Long-lived access keys and passwords are the single most common source of cloud breaches: they end up in Git repositories, container images, laptops, chat logs and CI variables, and they work from anywhere until someone notices. Modern cloud platforms let workloads authenticate **without any stored secret**; for the secrets that remain, a secrets manager makes them rotatable and auditable.

## Identities for workloads in the cloud

Every cloud workload type can receive short-lived credentials automatically:

| Workload | AWS | Azure | Google Cloud |
| --- | --- | --- | --- |
| VMs | Instance profile (IAM role) | Managed identity | Attached service account |
| Containers on Kubernetes | EKS Pod Identity / IRSA | AKS Workload Identity | GKE Workload Identity Federation |
| Serverless | Lambda execution role | Function managed identity | Function/Cloud Run service account |

The SDKs pick up credentials automatically; credentials rotate every few hours. Give **each workload its own identity** with least privilege; never share one "app" role across many services.

Protect the credential path: **IMDSv2** (session-token metadata) on AWS, disable unneeded metadata access in containers, and alert when instance credentials are used from outside their instance (GuardDuty detects this).

## Workloads outside the cloud

- **CI/CD:** OIDC federation from GitHub Actions, GitLab, Azure DevOps (see the CI/CD course), with trust restricted to specific repositories, branches or environments.
- **Other clouds and Kubernetes clusters:** workload identity federation using the platform's OIDC tokens.
- **On-premises servers:** AWS IAM Roles Anywhere (X.509 certificates), Azure Arc managed identities, Google workload identity federation with your identity provider.

The goal: **no long-lived cloud access keys anywhere**. Track remaining keys, their age and last use, and eliminate them.

## Secrets that remain

Database passwords, third-party API tokens, signing keys and webhook secrets still exist. Store them in a **secrets manager**: AWS Secrets Manager or Parameter Store (SecureString), Azure Key Vault, Google Secret Manager, HashiCorp Vault.

- **Access by identity:** the workload's role is allowed to read only its own secrets (`secretsmanager:GetSecretValue` on specific ARNs); every read is logged.
- **Rotation:** automatic rotation for database credentials (managed rotation functions), with applications reading the current value at start-up or on authentication failure.
- **Better than rotation: no password at all** where supported (IAM database authentication for RDS/Aurora, Entra authentication for Azure SQL, Cloud SQL IAM authentication), or **dynamic secrets** (Vault issues a database user per application instance with a short lifetime).
- **Delivery:** fetch at runtime via SDK, or mount via the Kubernetes Secrets Store CSI driver / External Secrets Operator; don't bake into images or plain environment files.
- **Separate secrets per environment**; developers don't need production secrets.

```python
# reading a secret at runtime with the workload's own identity (AWS SDK for Python)
import json, boto3

def database_credentials():
    client = boto3.client("secretsmanager")
    value = client.get_secret_value(SecretId="prod/shop/db")["SecretString"]
    return json.loads(value)          # {"username": "...", "password": "..."}; never log it
```

## When a secret leaks

1. **Revoke or rotate immediately** (assume it's already used; bots find keys in public repositories within minutes).
2. **Investigate** audit logs for its use: which API calls, from which IPs, since when.
3. **Contain** any resources created by the attacker; check for persistence (new users, keys, roles).
4. **Remove** it from the source (history rewrite, image rebuild) and fix the process: secret scanning with push protection, pre-commit hooks, moving to workload identity.

GitHub secret scanning partners with cloud providers: AWS, Azure and Google are notified of their keys found in public repositories and may quarantine them automatically.

## Common mistakes

- **Access keys in code, images or CI variables** when workload identity or OIDC is available.
- **One shared identity** for many services.
- **Secrets manager readable by everyone** in the account.
- **Rotating a leaked key without investigating** what was done with it.

## Try it

1. A Python service on EKS reads an S3 bucket using an access key stored in a Kubernetes Secret. Describe the better design.
2. Your scanner finds a cloud access key committed to a public repository 3 days ago. List your steps.

Possible answers: 1. Create an IAM role with read access to that bucket only, associate it with the service's Kubernetes service account via EKS Pod Identity (or IRSA), remove the key from the Secret and delete the IAM user/key; the SDK picks up short-lived credentials automatically. 2. Deactivate and delete the key immediately (create a replacement only if still needed, preferably moving to a role); review CloudTrail for all activity by that key over the past 3 days (and earlier); remove any resources, users, keys or roles the attacker created; check costs and data access; remove the secret from the repository history; add secret scanning with push protection and migrate the workload to role-based credentials.

## Summary

- Give every workload its own short-lived identity: instance roles, managed identities, service accounts, pod identities.
- Federate external workloads (CI, other clouds, on-premises) instead of using access keys.
- Keep remaining secrets in a secrets manager with per-workload access, rotation or passwordless authentication, and runtime delivery.
- Treat leaks as incidents: revoke, investigate, contain, fix the process.

## Key terms

- **Workload identity:** An identity assigned to software rather than a person.
- **Managed identity / instance profile / service account:** Provider mechanisms for workload credentials.
- **Workload identity federation:** Trusting external identity tokens instead of keys.
- **Secrets manager:** A service for storing, rotating and auditing secrets.
- **Dynamic secret:** A short-lived credential generated on demand.
