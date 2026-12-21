---
title: Least privilege and access reviews
module: 4
position: 2
minutes: 30
objectives:
  - Apply least privilege and separation of duties
  - Run access reviews and certifications
  - Use just-in-time access
skills: [access-control-design]
sources:
  - title: "NIST SP 800-53 Rev. 5: AC-5 Separation of duties and AC-6 Least privilege"
    url: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
  - title: "Microsoft: What are access reviews?"
    url: https://learn.microsoft.com/en-us/entra/id-governance/access-reviews-overview
---

## Why this matters

When an account is compromised, the damage equals its access. A support agent with read access to one system is a contained incident; a support agent who quietly gathered admin rights over five years is a company-wide breach. **Least privilege** limits the blast radius, and **access reviews** keep it limited over time. Both are required by standards such as ISO 27001, SOC 2 and PCI DSS.

## Least privilege

Give each identity the **minimum access** it needs, for the **minimum time**:

- Start from **no access** and add what's justified.
- Separate **everyday** and **admin** accounts: read email as `anna`, administer servers as `anna-adm`.
- Scope narrowly: one database rather than all, read rather than write.
- Prefer **time-bound** grants with an end date.

## Separation of duties (SoD)

No single person should be able to complete a sensitive process alone. Classic **toxic combinations**:

- Create a supplier **and** approve payments to it.
- Write code **and** deploy it to production unreviewed.
- Request access **and** approve their own request.

Define SoD rules and check them whenever access changes.

## Access reviews

Periodically (quarterly for privileged or sensitive access, at least annually for the rest), **reviewers** confirm each user's access is still needed. Reviewers are usually managers or application owners. Make them effective:

- Show **context**: last used date, how the access was granted, peer comparison.
- Flag **outliers** and SoD conflicts first.
- **Revoke automatically** if a reviewer doesn't respond or chooses "remove".
- Watch for **rubber-stamping** (approving everything in seconds).

```python
from datetime import date

access = [
    ("anna", "erp:supplier-create", date(2026, 12, 20)), ("anna", "erp:payment-approve", date(2026, 12, 19)),
    ("oleg", "crm:admin", date(2026, 3, 1)), ("oleg", "crm:read", date(2026, 12, 21)),
    ("ivan", "prod:deploy", date(2026, 12, 18)), ("ivan", "repo:write", date(2026, 12, 21)),
    ("maria", "erp:payment-approve", date(2026, 12, 15)),
]
TOXIC = [("erp:supplier-create", "erp:payment-approve"), ("repo:write", "prod:deploy")]
today, unused_days = date(2026, 12, 22), 90

by_user = {}
for user, perm, last in access:
    by_user.setdefault(user, {})[perm] = last

for user, perms in by_user.items():
    findings = [f"SoD conflict {a} + {b}" for a, b in TOXIC if a in perms and b in perms]
    findings += [f"{p} unused for {(today - d).days} days" for p, d in perms.items() if (today - d).days > unused_days]
    print(f"{user:6} {'; '.join(findings) if findings else 'no findings'}")
```

```text
anna   SoD conflict erp:supplier-create + erp:payment-approve
oleg   crm:admin unused for 296 days
ivan   SoD conflict repo:write + prod:deploy
maria  no findings
```

Ivan's combination may be acceptable if every deploy needs another person's code review; then record it as a **documented exception** with a compensating control, rather than ignoring it.

## Just-in-time (JIT) access

Instead of standing admin rights, users **request elevation** for a task, with a reason and often an approval, and the access **expires** automatically (for example after 2 hours). Examples: Entra ID Privileged Identity Management, AWS IAM Identity Center with temporary elevation, Teleport, or a ticket-driven workflow. JIT shrinks the number of accounts that are admins at any moment from dozens to nearly zero.

## Common mistakes

- **Copying another user's access** ("give the new hire what Oleg has").
- **Permanent admin rights** for convenience.
- **Reviews with no context**, leading to rubber-stamping.
- **Not acting on review results.**
- **Ignoring SoD in small teams**; at least add compensating controls such as second approval or logging.

## Try it

A three-person finance team can't fully separate supplier creation and payment approval. Suggest compensating controls.

Possible answer: require a second person's approval in the ERP for payments to newly created suppliers, alert the finance lead on any supplier created and paid by the same person, review supplier bank-detail changes monthly, and have an external accountant sample payments quarterly.

## Summary

- Least privilege minimises the access and time each identity has, limiting damage from compromise.
- Separation of duties prevents one person completing sensitive processes; check toxic combinations.
- Regular, context-rich access reviews and just-in-time elevation keep access minimal over time.

## Key terms

- **Least privilege:** Granting only the access needed, only for as long as needed.
- **Separation of duties:** Splitting sensitive tasks so no one person can complete them alone.
- **Toxic combination:** Permissions that together enable fraud or abuse.
- **Access review (certification):** Periodic confirmation that access is still needed.
- **Just-in-time access:** Temporary elevation granted on request.
- **Compensating control:** An alternative safeguard when the ideal control isn't possible.
