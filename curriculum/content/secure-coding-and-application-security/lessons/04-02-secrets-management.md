---
title: Secrets management
module: 4
position: 2
minutes: 30
objectives:
  - Keep secrets out of code and repositories
  - Use secret stores and rotation
  - Detect leaked secrets
skills: [secure-sdlc-devsecops]
sources:
  - title: "OWASP Secrets Management Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
  - title: "Gitleaks"
    url: https://github.com/gitleaks/gitleaks
  - title: "GitHub: About secret scanning"
    url: https://docs.github.com/en/code-security/secret-scanning/about-secret-scanning
---

## Why this matters

Database passwords, API keys, signing keys and cloud credentials are the keys to the kingdom. Leaked secrets in public repositories are found by bots within minutes, and secrets in private repositories spread to every laptop, CI log and backup. GitHub alone reports millions of secrets detected in public commits each year. Treat secrets as toxic: keep them out of code, limit them, rotate them.

## Where secrets should (and shouldn't) live

| Bad | Better |
|---|---|
| Hard-coded in source (`API_KEY = "sk_live_..."`) | Read from the environment or a secret store at runtime |
| `.env` files committed to Git | `.env` in `.gitignore`, an `.env.example` with placeholders |
| Shared in chat or email | A password manager or secret store with access control |
| In container images or front-end bundles | Injected at runtime; front ends never get server secrets |
| Long-lived static cloud keys | Workload identity (IAM roles, OIDC federation from CI) and short-lived credentials |
| In logs and error messages | Redacted (lesson 4.3) |

**Secret stores**: HashiCorp Vault / OpenBao, cloud services (AWS Secrets Manager, Azure Key Vault, Google Secret Manager, Yandex Lockbox), Kubernetes Secrets (encrypt at rest, restrict RBAC, or use External Secrets Operator), and CI/CD secret variables (GitHub Actions secrets, GitLab CI variables, Render or Heroku environment variables).

## Least privilege, short lifetimes, rotation

- One secret per service and environment; never reuse production secrets in development.
- Minimal permissions (a read-only database user for a reporting job).
- **Dynamic secrets** (Vault can create a database user per lease that expires automatically).
- **Rotate** on a schedule and immediately after suspected exposure; design apps to reload secrets without redeploying.

## Detecting leaks

Scan code and history **before** commits (pre-commit hooks), in CI, and continuously on the hosting platform (GitHub secret scanning with push protection, GitLab secret detection). Tools: Gitleaks, TruffleHog, detect-secrets. They combine provider-specific patterns with entropy checks:

```python
import math, re

PATTERNS = {
    "AWS access key ID": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "Private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "Password assignment": re.compile(r"(?i)\b\w*(password|passwd|secret|token)\w*\s*[:=]\s*['\"]?([^'\"\s]{8,})"),
    "Postgres URL with password": re.compile(r"postgres(?:ql)?://[^:\s]+:[^@\s]+@"),
}

def entropy(s: str) -> float:
    return -sum(s.count(c) / len(s) * math.log2(s.count(c) / len(s)) for c in set(s))

files = {   # fake, deliberately invalid example values
    "settings.py": 'DEBUG = False\nDB_PASSWORD = "Winter2026!x"\nTIMEOUT = 30\n',
    "deploy.sh": "export AWS_ACCESS_KEY_ID=AKIAEXAMPLEFAKE12345\n",
    ".env.example": "DATABASE_URL=postgresql://app:CHANGE_ME@localhost/app\n",
    "README.md": "Set API_TOKEN in your environment.\n",
    "config.yaml": "signing_key: q8Zr2VxT9mLp4WcK7nB1sD6fH3jY0aEu\n",
}
for name, text in files.items():
    for lineno, line in enumerate(text.splitlines(), 1):
        found = [label for label, rx in PATTERNS.items() if rx.search(line)]
        long_tokens = [t for t in re.findall(r"[A-Za-z0-9+/_\-]{24,}", line) if entropy(t) > 4.0]
        if long_tokens: found.append(f"high-entropy string ({entropy(long_tokens[0]):.1f} bits/char)")
        if found: print(f"{name}:{lineno}: {', '.join(found)}")
```

```text
settings.py:2: Password assignment
deploy.sh:1: AWS access key ID
.env.example:1: Postgres URL with password
config.yaml:1: high-entropy string (5.0 bits/char)
```

Note the `.env.example` hit: placeholders like `CHANGE_ME` still match, which is why scanners support allow-lists for known false positives. Real scanners also **verify** some findings by testing the credential against the provider's API.

## When a secret leaks

1. **Revoke or rotate it immediately**: deleting the commit isn't enough (forks, clones, caches and bots already have it).
2. **Check logs** for use of the secret since the leak (cloud audit logs, database connections).
3. Remove it from history if needed (`git filter-repo`, BFG) and from CI logs and images.
4. Fix the cause (missing `.gitignore`, no pre-commit hook) and record the incident.

## Common mistakes

- **"It's a private repository"**: access widens over time, and laptops and CI get compromised.
- **Deleting the commit without rotating** the secret.
- **Secrets in build arguments or image layers** (`docker history` shows them).
- **One shared admin key** for every service and environment.
- **Printing environment variables** in CI logs or error pages.

## Try it

A developer pushed a production database URL with a password to a public GitHub repository an hour ago and then force-pushed to remove it. What do you do?

Possible answer: treat it as compromised: rotate the database password immediately (and any other secret in the same commit), update the deployment's secret store and restart services; review database logs for connections from unknown IPs since the push and check for data access or changes; restrict network access to the database (allow-list, private networking); confirm the commit is gone from the repository and ask GitHub to purge cached views if necessary; enable secret scanning with push protection and a pre-commit Gitleaks hook; document the incident.

## Summary

- Keep secrets out of code, repositories, images and logs; load them at runtime from secret stores or workload identity.
- Use one least-privileged secret per service and environment, with short lifetimes and rotation.
- Scan for leaks before commit, in CI and on the platform; on a leak, revoke and rotate first, then investigate.

## Key terms

- **Secret:** A credential granting access (password, key, token).
- **Secret store:** A system for storing and controlling access to secrets.
- **Rotation:** Replacing a secret with a new one.
- **Dynamic secret:** A secret generated on demand with a short lease.
- **Secret scanning:** Detecting secrets in code, history and logs.
- **Workload identity:** Short-lived credentials issued to a service by its platform.
