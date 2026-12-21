---
title: The identity lifecycle
module: 1
position: 3
minutes: 30
objectives:
  - Manage joiners, movers and leavers
  - Use a source of truth for identities
  - Prevent orphaned and stale accounts
skills: [identity-security-operations]
sources:
  - title: "NIST SP 800-53 Rev. 5: AC-2 Account Management"
    url: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
  - title: "Microsoft: Identity lifecycle management in Entra ID"
    url: https://learn.microsoft.com/en-us/entra/id-governance/what-is-identity-lifecycle-management
---

## Why this matters

Access goes wrong slowly. A new employee waits three days for accounts. Someone changes teams and keeps their old permissions. A contractor leaves and their VPN account stays active for a year. Each is a security risk or a productivity cost, and auditors check exactly these things.

## Joiner, mover, leaver

| Event | What should happen |
|---|---|
| **Joiner** | Create the identity from HR data; grant the role's **birthright** access (email, chat, intranet) on day one; request anything else |
| **Mover** | Grant the new role's access **and remove the old role's** access |
| **Leaver** | Disable accounts at once (same day, or the same hour for terminations), revoke sessions and tokens, recover devices, transfer data ownership, then delete after a retention period |

The mover step is the most often forgotten. People who move several times accumulate permissions, called **privilege creep**.

## A source of truth

Identity data should flow from one **authoritative source**, usually the **HR system** for employees and a vendor-management system for contractors. The identity platform reads status changes (hire, transfer, termination) and acts automatically. Contractors and temporary staff should always have an **end date**.

## Finding orphaned and stale accounts

An **orphaned account** has no current owner (the person left). A **stale account** hasn't been used for a long time. Both are favourite targets because nobody notices them being misused.

```python
from datetime import date

hr = {"anna": "active", "oleg": "active", "ivan": "terminated", "maria": "active"}   # authoritative source
accounts = [
    {"user": "anna", "system": "vpn", "last_login": date(2026, 12, 18)},
    {"user": "ivan", "system": "vpn", "last_login": date(2026, 11, 2)},
    {"user": "maria", "system": "crm", "last_login": date(2026, 4, 30)},
    {"user": "svc-backup", "system": "db", "last_login": date(2026, 12, 21)},
    {"user": "test1", "system": "crm", "last_login": date(2025, 8, 1)},
]
service_accounts = {"svc-backup": "oleg"}           # every non-human account needs a human owner
today, stale_days = date(2026, 12, 22), 90

for a in accounts:
    u = a["user"]
    idle = (today - a["last_login"]).days
    if u in service_accounts:
        status = f"service account, owner {service_accounts[u]}"
    elif u not in hr:
        status = "ORPHANED: not in HR, no owner"
    elif hr[u] != "active":
        status = "LEAVER STILL ENABLED: disable now"
    elif idle > stale_days:
        status = f"STALE: unused for {idle} days, confirm or disable"
    else:
        status = "ok"
    print(f"{u:11} {a['system']:4} {status}")
```

```text
anna        vpn  ok
ivan        vpn  LEAVER STILL ENABLED: disable now
maria       crm  STALE: unused for 236 days, confirm or disable
svc-backup  db   service account, owner oleg
test1       crm  ORPHANED: not in HR, no owner
```

Run checks like this every day automatically, not once a year before an audit.

## Accounts that don't fit

- **Shared accounts** (a single `admin` used by five people) break accountability. Replace them with personal accounts, or put them in a privileged access vault that records who used them.
- **Service accounts** need a named human owner, a purpose and a review date.
- **Guest accounts** for partners should expire automatically.

## Common mistakes

- **No mover process**, so access only grows.
- **Manual leaver processing** that waits for an IT ticket.
- **Disabling the account but not revoking active sessions and tokens.**
- **Ownerless service and test accounts.**
- **Several conflicting sources of truth.**

## Try it

Oleg moves from Sales to Finance. List what should be added, what should be removed and who should approve.

Possible answer: add the Finance role's access (accounting system, finance shared drives) approved by the Finance manager or granted as birthright for the role; remove Sales access (CRM, sales drives, discount approval rights) automatically on the transfer date; the old manager confirms any temporary overlap needed for handover, with an end date.

## Summary

- Manage identities through joiner, mover and leaver events driven by an authoritative source such as HR.
- Movers must lose old access; leavers must be disabled quickly, including sessions and tokens.
- Find orphaned, stale, shared and ownerless accounts automatically and often.

## Key terms

- **Joiner–mover–leaver (JML):** The lifecycle events of an identity.
- **Birthright access:** Access everyone in a role gets automatically.
- **Privilege creep:** Accumulating access over time.
- **Orphaned account:** An account with no current owner.
- **Authoritative source:** The system trusted as the truth about identities.
