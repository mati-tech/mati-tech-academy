---
title: Security design principles
module: 1
position: 2
minutes: 35
objectives:
  - Apply defence in depth, least privilege and secure defaults
  - Design for failure and compromise
  - Recognise principle violations in designs
skills: [security-architecture-design]
sources:
  - title: "Saltzer and Schroeder (1975): The protection of information in computer systems"
    url: https://web.mit.edu/Saltzer/www/publications/protection/
  - title: "UK NCSC: Secure design principles"
    url: https://www.ncsc.gov.uk/collection/cyber-security-design-principles
  - title: "OWASP Developer Guide: security principles"
    url: https://owasp.org/www-project-developer-guide/
---

## Why this matters

Technologies change every few years; good security principles have lasted since Saltzer and Schroeder wrote them down in 1975. They let you reason about any design, from a mainframe to a serverless app, and spot weaknesses before an attacker does. Most architecture reviews come down to asking which principles a design follows and which it violates.

## The core principles

| Principle | Meaning | Design example |
|---|---|---|
| **Least privilege** | Every user, service and process gets only the access it needs, for as long as it needs it | A reporting service has read-only access to one database schema, not admin on the server |
| **Defence in depth** | Several independent layers, so one failure isn't fatal | MFA + device compliance + network segmentation + EDR + monitoring |
| **Secure defaults** (fail-safe defaults) | Default deny; secure configuration out of the box | New storage buckets private and encrypted by default |
| **Complete mediation** | Every access is checked, every time | Authorisation checked on every API request, not only at login |
| **Economy of mechanism** | Keep security mechanisms simple and small | One well-tested authentication library rather than custom code in each service |
| **Separation of duties / privilege** | Critical actions need more than one person or factor | Two-person approval for production key deletion |
| **Least common mechanism** | Minimise shared components between users of different trust | Separate tenants' data and processing |
| **Open design** | Security shouldn't depend on secret designs | Standard, public cryptography; secrecy only in keys |
| **Psychological acceptability** | Security must be usable or people bypass it | Passkeys and SSO instead of many complex passwords |
| **Minimise attack surface** | Fewer exposed interfaces, features and privileges | Disable unused services; private endpoints for management |
| **Fail securely** | Failures leave the system safe | If the authorisation service is down, deny rather than allow |

Modern additions: **assume breach** and **zero trust** (lesson 2.2), **secure by design and default** (CISA's initiative pushing vendors to ship secure products), and **design for recovery** (lesson 4.2).

## Checking a design against principles

A quick automated check of a few principles over a description of services and their permissions:

```python
services = {
    "web-frontend": {"internet_facing": True, "permissions": ["orders-api:call"], "secrets_in_env": False, "admin_ui_public": False},
    "orders-api": {"internet_facing": False, "permissions": ["orders-db:read", "orders-db:write", "payments-api:call"], "secrets_in_env": False, "admin_ui_public": False},
    "reporting-job": {"internet_facing": False, "permissions": ["orders-db:admin", "customers-db:admin"], "secrets_in_env": True, "admin_ui_public": False},
    "legacy-crm": {"internet_facing": True, "permissions": ["customers-db:read", "customers-db:write"], "secrets_in_env": True, "admin_ui_public": True},
}
needs = {"reporting-job": {"orders-db:read", "customers-db:read"}}

for name, s in services.items():
    issues = []
    extra = set(s["permissions"]) - needs.get(name, set(s["permissions"]))
    if any(p.endswith(":admin") for p in s["permissions"]) or extra:
        issues.append(f"least privilege: has {sorted(extra) or 'admin rights'} beyond its needs")
    if s["secrets_in_env"]:
        issues.append("secrets in plain environment variables: use a secrets manager")
    if s["admin_ui_public"]:
        issues.append("attack surface: admin interface exposed to the internet")
    if s["internet_facing"] and any(p.startswith("customers-db") for p in s["permissions"]):
        issues.append("defence in depth: internet-facing component talks directly to the customer database")
    print(f"{name:14} " + ("OK" if not issues else "\n               - ".join([""] + issues).lstrip()))
```

```text
web-frontend   OK
orders-api     OK
reporting-job  - least privilege: has ['customers-db:admin', 'orders-db:admin'] beyond its needs
               - secrets in plain environment variables: use a secrets manager
legacy-crm     - secrets in plain environment variables: use a secrets manager
               - attack surface: admin interface exposed to the internet
               - defence in depth: internet-facing component talks directly to the customer database
```

Real reviews use richer models (infrastructure as code scanning, cloud permission analysis, threat models), but the questions are the same.

## Trade-offs

Principles conflict with each other and with business needs: defence in depth adds complexity (against economy of mechanism); strict least privilege slows teams down unless access requests are fast and automated; failing closed may stop a hospital system when an authorisation service fails, so it needs a safe, audited emergency ("break glass") path. Make trade-offs explicit and record them.

## Common mistakes

- **Broad "admin" permissions** for convenience.
- **Single layer of defence** (only the perimeter firewall).
- **Insecure defaults** that rely on users to harden.
- **Custom cryptography or authentication.**
- **Failing open** when a security component is unavailable.

## Try it

Name the principle each statement violates: (a) "Every microservice uses the same database admin account." (b) "If the fraud check times out, we approve the payment." (c) "Our protocol is secure because nobody knows how it works." (d) "Users must change a 16-character password every 30 days."

Possible answer: (a) least privilege (and least common mechanism); (b) fail securely (fail-safe defaults); (c) open design (security through obscurity); (d) psychological acceptability (users will write passwords down or use predictable patterns; modern guidance such as NIST SP 800-63B recommends against forced periodic changes).

## Summary

- Classic principles (least privilege, defence in depth, secure defaults, complete mediation, economy of mechanism, separation of duties, open design, psychological acceptability, minimal attack surface, fail securely) apply to any design.
- Modern additions include assume breach, zero trust, secure by design and design for recovery.
- Check designs against principles, and make trade-offs between them explicit.

## Key terms

- **Least privilege:** Only the access needed, only while needed.
- **Defence in depth:** Multiple independent layers of protection.
- **Complete mediation:** Checking every access.
- **Fail securely:** Remaining safe when components fail.
- **Attack surface:** All the points where an attacker could interact with a system.
- **Security through obscurity:** Relying on secrecy of design (to avoid).
