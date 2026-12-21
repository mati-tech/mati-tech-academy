---
title: Workload identities and secrets
module: 5
position: 2
minutes: 30
objectives:
  - Manage service accounts and API keys
  - Use workload identity federation instead of static keys
  - Store and rotate secrets
skills: [identity-security-operations]
sources:
  - title: "OWASP Secrets Management Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
  - title: "GitHub Docs: About security hardening with OpenID Connect"
    url: https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect
  - title: "GitHub Docs: About secret scanning"
    url: https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning
---

## Why this matters

Applications, CI pipelines, containers and scripts all need credentials to call databases and APIs. These **non-human identities** usually outnumber people, rarely have MFA and are often forgotten. Leaked API keys in public repositories are found by bots within minutes and abused for crypto-mining, data theft and spam.

## Kinds of workload credentials

| Credential | Risk | Better option |
|---|---|---|
| Hard-coded password or key in code | Leaks with the code, never rotated | Secrets manager |
| Static API key in an environment variable | Long-lived, copied around | Short-lived tokens |
| Cloud access key for CI | Valid until revoked, often over-privileged | **Workload identity federation** |
| Service account with a password | Shared, unrotated | Managed identities (gMSA, Azure managed identity) |
| Client certificate | Good, if issued and rotated automatically | Automated PKI, mTLS (SPIFFE) |

## Workload identity federation

The best secret is **no secret**. Platforms that can prove what a workload is can issue it a signed token, which the cloud exchanges for short-lived credentials:

1. A GitHub Actions job requests an **OIDC token** from GitHub, signed by GitHub, with claims such as `repo:mati-tech/shop:ref:refs/heads/main`.
2. The job presents it to AWS STS (or Azure, GCP, Vault).
3. The cloud checks the signature and that the claims match a **trust policy** (only this repository and branch may assume this role).
4. It returns credentials valid for about an hour.

Nothing long-lived is stored in the repository. The same pattern works for Kubernetes service accounts, cloud VMs (instance roles, managed identities) and between clouds.

## Secrets managers and rotation

When a secret is unavoidable (a third-party API key, a database password):

- Store it in a **secrets manager** (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager, Kubernetes secrets with encryption at rest), and fetch it at runtime.
- Grant each workload access only to **its own** secrets.
- **Rotate** regularly and immediately after any exposure; prefer **dynamic secrets** (Vault creates a database user per application instance with a short lease).
- Log every secret access.

## Finding leaked secrets

Scan repositories and CI logs before and after commits. Tools such as **gitleaks**, **TruffleHog** and GitHub **secret scanning with push protection** match known key formats:

```python
import re

PATTERNS = {
    "AWS access key ID": r"\b(AKIA|ASIA)[0-9A-Z]{16}\b",
    "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{36}\b",
    "Private key": r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
    "Password assignment": r"(?i)(password|passwd|secret)\w*\s*[:=]\s*['\"][^'\"]{6,}['\"]",
}

code = '''
DB_HOST = "db.internal"
DB_PASSWORD = "Sup3rS3cret!"
aws_key = "AKIAIOSFODNN7EXAMPLE"
token = os.environ["GITHUB_TOKEN"]
-----BEGIN OPENSSH PRIVATE KEY-----
'''

for n, line in enumerate(code.strip().splitlines(), 1):
    for name, pattern in PATTERNS.items():
        if re.search(pattern, line):
            print(f"line {n}: possible {name}")
```

```text
line 2: possible Password assignment
line 3: possible AWS access key ID
line 5: possible Private key
```

Reading the token from an environment variable (line 4) isn't flagged: that's the right pattern. If a real secret leaks, **revoke and rotate it first**, then clean history; deleting the commit isn't enough, because it's already been copied.

## Common mistakes

- **Secrets committed to Git**, including in "private" repositories and Dockerfiles.
- **One powerful key shared by many services.**
- **Static cloud keys in CI** when OIDC federation is available.
- **Secrets printed in logs** or error messages.
- **No owner or inventory** of service accounts and keys.

## Try it

A deployment pipeline stores an AWS access key with AdministratorAccess as a CI secret. Describe a safer design.

Possible answer: remove the key and configure OIDC federation from the CI provider to an AWS role whose trust policy allows only the specific repository and the `main` branch (or a protected environment). Give that role only the permissions deployment needs (for example updating one ECS service and pushing to one ECR repository), and log its use in CloudTrail.

## Summary

- Non-human identities are numerous and risky; inventory them and give each an owner.
- Prefer workload identity federation and managed identities, which issue short-lived credentials without stored secrets.
- Keep unavoidable secrets in a secrets manager, rotate them, scan for leaks and revoke first when they escape.

## Key terms

- **Non-human identity:** An identity used by software rather than a person.
- **Workload identity federation:** Exchanging a platform-signed token for short-lived cloud credentials.
- **Secrets manager:** A service that stores and controls access to secrets.
- **Dynamic secret:** A credential created on demand with a short lease.
- **Secret scanning:** Automatically detecting credentials in code and logs.
- **Managed identity:** A cloud-provided identity for a resource with no stored secret.
