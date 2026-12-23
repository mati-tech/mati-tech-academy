---
title: Secure design principles
module: 1
position: 3
minutes: 30
objectives:
  - Apply least privilege and defence in depth
  - Choose secure defaults and fail securely
  - Minimise attack surface
skills: [application-security]
sources:
  - title: "Saltzer and Schroeder: The Protection of Information in Computer Systems (1975)"
    url: https://doi.org/10.1109/PROC.1975.9939
  - title: "OWASP Secure by Design Framework"
    url: https://owasp.org/www-project-secure-by-design-framework/
  - title: "CISA: Secure by Design"
    url: https://www.cisa.gov/securebydesign
---

## Why this matters

Individual bugs come and go, but design decisions decide how bad a bug can be. If the web server runs as root, one injection flaw gives away the machine; if it runs as a limited user in a container with read-only files and no network access to the database admin port, the same flaw is contained. Many of these principles were described by Saltzer and Schroeder in 1975 and are still the foundation of secure design.

## Core principles

| Principle | Meaning | Example |
|---|---|---|
| **Least privilege** | Every user, process and component gets only the permissions it needs | The app's database user can `SELECT/INSERT/UPDATE` its tables, not `DROP` or read other schemas |
| **Defence in depth** | Several independent layers, so one failure isn't fatal | Input validation + parameterised queries + least-privilege DB user + monitoring |
| **Secure defaults** | The default configuration is the safe one | New accounts have no admin rights; debug off; TLS required |
| **Fail securely** | Errors deny access rather than allow it | If the authorisation service is down, refuse, don't skip the check |
| **Complete mediation** | Check authorisation on every access, not just the first | Verify ownership on each API request, not only when showing the menu |
| **Minimise attack surface** | Fewer features, endpoints, ports and dependencies to attack | Remove unused endpoints, admin panels on the internet, sample apps |
| **Separation of duties** | Critical actions need more than one person or component | Code changes need review; payments above a limit need approval |
| **Economy of mechanism** | Keep security mechanisms simple | One well-tested auth library instead of custom checks everywhere |
| **Don't rely on obscurity** | Security must hold even if attackers know the design | Hidden URLs aren't access control |
| **Zero trust** | Don't trust requests because of their network location | Internal services authenticate each other |

## Fail securely in code

```python
class AuthzServiceDown(Exception): ...

def remote_check(user, action, resource, service_up=True):
    if not service_up:
        raise AuthzServiceDown("authorisation service timeout")
    return user == resource["owner"] or (action == "read" and resource.get("public", False))

def can_access_insecure(user, action, resource, service_up=True):
    try:
        return remote_check(user, action, resource, service_up)
    except Exception:
        return True                               # "don't block users when something breaks"

def can_access(user, action, resource, service_up=True):
    try:
        return remote_check(user, action, resource, service_up)
    except AuthzServiceDown:
        return False                              # deny on failure, and alert
    # any other exception propagates: it's a bug, not a reason to allow access

doc = {"owner": "anna", "public": False}
for svc in (True, False):
    print(f"service up={svc}: insecure lets ivan edit: {can_access_insecure('ivan', 'edit', doc, svc)}; "
          f"secure lets ivan edit: {can_access('ivan', 'edit', doc, svc)}")
```

```text
service up=True: insecure lets ivan edit: False; secure lets ivan edit: False
service up=False: insecure lets ivan edit: True; secure lets ivan edit: False
```

## Security and usability

Security that's too painful gets bypassed (passwords on sticky notes, shared admin accounts). Good design makes the secure path the easy path: single sign-on with MFA, secure-by-default frameworks, safe APIs (an ORM that parameterises queries automatically), and clear error messages that don't leak details.

## Secure by design and by default

Government agencies (CISA in the US, NCSC in the UK and others) push vendors to ship products **secure by design** (vulnerability classes eliminated in architecture, for example by memory-safe languages and parameterised data access) and **secure by default** (MFA on, logging on, no default passwords). Many of these principles also appear in standards such as ISO/IEC 27001 Annex A and Russia's FSTEC requirements for secure software development (GOST R 56939).

## Common mistakes

- **Running services as root/administrator** or with wildcard cloud permissions.
- **Single layer of defence** (only a WAF, only frontend validation).
- **Fail-open error handling** in authentication or authorisation.
- **Security through obscurity**: secret URLs, hidden form fields, custom "encryption".
- **Feature creep** that grows the attack surface without review.

## Try it

A reporting microservice needs to read sales data and generate PDFs. It currently uses the database's owner account, runs as root in its container, exposes a debug endpoint and can reach the internet. Apply the principles.

Possible answer: least privilege: a dedicated read-only database role limited to the views it needs; run as a non-root user with a read-only filesystem except a temp directory; remove the debug endpoint (minimise attack surface) or protect it behind authentication on an internal port; restrict egress to only required destinations (none, if PDFs are stored internally); authenticate callers (zero trust); add monitoring for unusual queries (defence in depth).

## Summary

- Design principles limit how much damage any single flaw can cause.
- Key principles: least privilege, defence in depth, secure defaults, fail securely, complete mediation, minimal attack surface, simplicity, no obscurity, zero trust.
- Make the secure path the easy one so security survives real use.

## Key terms

- **Least privilege:** Granting only necessary permissions.
- **Defence in depth:** Multiple independent security layers.
- **Fail securely:** Denying access when errors occur.
- **Complete mediation:** Checking authorisation on every access.
- **Attack surface:** All points where an attacker can interact with a system.
- **Zero trust:** Never trusting based on network location alone.
