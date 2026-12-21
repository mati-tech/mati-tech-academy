---
title: Provisioning and identity governance
module: 5
position: 3
minutes: 30
objectives:
  - Automate provisioning with SCIM
  - Connect HR systems to identity
  - Report on access for audits
skills: [identity-security-operations]
sources:
  - title: "RFC 7643: SCIM core schema"
    url: https://datatracker.ietf.org/doc/html/rfc7643
  - title: "RFC 7644: SCIM protocol"
    url: https://datatracker.ietf.org/doc/html/rfc7644
  - title: "Microsoft: What is identity governance?"
    url: https://learn.microsoft.com/en-us/entra/id-governance/identity-governance-overview
---

## Why this matters

SSO decides who can log in, but each application still keeps its own user accounts. If those are created by hand, leavers stay active in the CRM long after their SSO account is disabled. **Automated provisioning** creates, updates and removes accounts everywhere from one source, and **identity governance** proves to auditors that access is controlled.

## SCIM

**SCIM** (System for Cross-domain Identity Management, RFC 7643/7644) is a REST standard for managing users and groups in applications. The identity provider is the **SCIM client**; each SaaS app exposes a **SCIM server**:

| Operation | HTTP |
|---|---|
| Create user | `POST /scim/v2/Users` |
| Read users | `GET /scim/v2/Users?filter=userName eq "anna@example.com"` |
| Update | `PATCH /scim/v2/Users/{id}` (for example `active: false`) |
| Delete | `DELETE /scim/v2/Users/{id}` |
| Groups | `/scim/v2/Groups` with `members` |

Most providers deactivate (`active: false`) rather than delete at first, preserving data and audit history.

## How sync works

The IdP compares desired state (who should have the app, with which attributes) with the app's current state and sends the difference:

```python
import json

desired = {   # from the IdP: users assigned to the CRM app, built from HR data
    "anna@example.com": {"displayName": "Anna Petrova", "title": "Accountant", "groups": ["finance"]},
    "oleg@example.com": {"displayName": "Oleg Smirnov", "title": "Finance Manager", "groups": ["finance", "managers"]},
    "maria@example.com": {"displayName": "Maria Ivanova", "title": "Sales Rep", "groups": ["sales"]},
}
current = {   # from GET /Users on the CRM's SCIM endpoint
    "anna@example.com": {"displayName": "Anna Petrova", "title": "Accountant", "groups": ["finance"], "active": True},
    "oleg@example.com": {"displayName": "Oleg Smirnov", "title": "Sales Manager", "groups": ["sales", "managers"], "active": True},
    "ivan@example.com": {"displayName": "Ivan Kuznetsov", "title": "Developer", "groups": ["it"], "active": True},
}

ops = []
for user, attrs in desired.items():
    if user not in current:
        ops.append(("POST /Users", user, {"userName": user, **attrs, "active": True}))
    else:
        changes = {k: v for k, v in attrs.items() if current[user].get(k) != v}
        if changes: ops.append((f"PATCH /Users/{user}", user, changes))
for user, attrs in current.items():
    if user not in desired and attrs["active"]:
        ops.append((f"PATCH /Users/{user}", user, {"active": False}))

for op, user, body in ops:
    print(op.split(" ")[0], user, json.dumps(body))
```

```text
PATCH oleg@example.com {"title": "Finance Manager", "groups": ["finance", "managers"]}
POST maria@example.com {"userName": "maria@example.com", "displayName": "Maria Ivanova", "title": "Sales Rep", "groups": ["sales"], "active": true}
PATCH ivan@example.com {"active": false}
```

Maria, newly assigned to the app, is created; Oleg's move from Sales to Finance updates his title and groups; Ivan, who left, is deactivated. This is the joiner–mover–leaver process from lesson 1.3, carried out in every connected app.

## From HR to applications

A typical chain: **HR system** (hire, transfer, termination, end dates) → **identity platform** (creates the identity, assigns birthright groups by department and job title) → **SCIM and connectors** to SaaS and on-premises apps → **access requests** for anything beyond birthright, with approvals → **reviews** that remove what's no longer needed.

Apps without SCIM need connectors (LDAP, database, API) or, as a last resort, tickets for manual work, which should still be tracked.

## Governance and audit reporting

Identity governance and administration (IGA) tools (SailPoint, Saviynt, Entra ID Governance, open-source midPoint) add access requests, approval workflows, SoD rules, reviews and reports. Auditors typically ask for:

- A list of users with access to a sensitive system, and evidence each was approved.
- Proof leavers lost access promptly (termination date versus deactivation date).
- Completed access reviews with actions taken.
- Privileged account inventories and their reviews.

Keep these as reports you can run at any time, not spreadsheets assembled under deadline.

## Common mistakes

- **SSO without provisioning**, leaving local accounts active after offboarding.
- **Deleting immediately** and losing data or audit trails, or never deleting at all.
- **Assigning apps to individuals** instead of groups driven by HR attributes.
- **Manual "shadow" admin accounts** created inside apps and invisible to the IdP.
- **No evidence trail** for approvals.

## Try it

An auditor asks you to prove that everyone who left in the last quarter lost access to the finance system within 24 hours. What data do you need?

Possible answer: the HR termination dates for leavers in the quarter, and the finance system's (or IdP's provisioning log's) deactivation timestamps for the same people. Join them, compute the delay for each and list any over 24 hours with explanations.

## Summary

- Provisioning creates, updates and deactivates app accounts automatically; SCIM is the standard REST API for it.
- Sync compares desired state from HR-driven identity data with each app's current state.
- Governance adds requests, approvals, SoD, reviews and audit reports you can produce on demand.

## Key terms

- **Provisioning:** Creating and maintaining accounts in target systems.
- **Deprovisioning:** Disabling or removing accounts when access ends.
- **SCIM:** A standard REST protocol for user and group provisioning.
- **IGA:** Identity governance and administration.
- **Connector:** An integration that provisions a specific system.
