---
title: Containment, eradication and recovery
module: 4
position: 2
minutes: 30
objectives:
  - Choose containment strategies
  - Eradicate attacker access
  - Recover systems safely
skills: [incident-response-handling]
sources:
  - title: "NIST SP 800-61 Rev. 2 (archived, containment strategies)"
    url: https://csrc.nist.gov/pubs/sp/800/61/r2/final
  - title: "Microsoft: Incident response playbooks"
    url: https://learn.microsoft.com/en-us/security/operations/incident-response-playbooks
---

## Why this matters

Containment is where response turns into action, and where most mistakes happen: acting too slowly lets the attacker spread; acting too fast or incompletely tips them off, destroys evidence, or leaves a back door that brings them straight back. Good responders choose deliberately.

## Containment

Goal: stop further damage while preserving evidence.

| Option | Use when | Trade-off |
|---|---|---|
| **EDR network isolation** | A host is compromised | Keeps the machine running for forensics; quick and reversible |
| **Disable or reset accounts, revoke sessions** | Credentials are compromised | May disrupt users; must include tokens and MFA methods |
| **Block IPs, domains, hashes** | Known C2 or malware | Attackers change infrastructure |
| **Segment or shut down network links** | Fast-spreading worm or ransomware | Business disruption |
| **Take a service offline** | Exploited internet-facing app | Downtime |

Two strategic choices:

- **Immediate containment** for active damage (ransomware, exfiltration in progress).
- **Observe, then contain all at once** for a stealthy intruder whose full footprint is unknown. Removing one piece at a time warns the attacker, who then changes tactics. Scope first, then cut all access in one coordinated action.

**Short-term** containment buys time (isolation); **long-term** containment keeps the business running safely while you eradicate (temporary rebuilt systems, extra monitoring, firewall rules).

## Preserve before you change

Before reimaging or powering off: capture memory and key artefacts where the playbook says so (lesson 5.1), export relevant logs, and record what you do and when in the incident log.

## Eradication

Remove every attacker foothold:

- **Malware and tools** on all affected hosts (scope from hunting across the estate, not just the first host).
- **Persistence**: scheduled tasks, services, Run keys, WMI subscriptions, web shells, new accounts, SSH keys, cloud access keys, OAuth apps, mailbox forwarding rules.
- **Credentials**: reset passwords of affected accounts, service accounts and admins; in a domain compromise, reset `krbtgt` **twice** (with time for replication between resets) to invalidate forged Kerberos tickets.
- **The entry point**: patch the vulnerability, fix the misconfiguration, block the phishing source.

For servers, **rebuilding** from known-good images is usually safer than cleaning: you can rarely prove a cleaned system is clean.

## Recovery

- Restore from backups verified to predate the compromise and scanned before use.
- Bring systems back **in priority order** (identity first: domain controllers or IdP, then core infrastructure, then business applications).
- Monitor closely afterwards for signs of return: the same IOCs, new persistence, logons from affected accounts.
- Decide with the business when to return to normal operations.

```python
steps = [  # a recovery order check: each system lists what it depends on
    ("dc01 (Active Directory)", []), ("dns", ["dc01 (Active Directory)"]),
    ("file-server", ["dc01 (Active Directory)", "dns"]), ("erp-db", ["dc01 (Active Directory)", "dns"]),
    ("erp-app", ["erp-db"]), ("web-shop", ["erp-app", "dns"]),
]
restored, order = set(), []
while len(order) < len(steps):
    for name, deps in steps:
        if name not in restored and all(d in restored for d in deps):
            restored.add(name); order.append(name)
print("recovery order:", " -> ".join(order))
```

```text
recovery order: dc01 (Active Directory) -> dns -> file-server -> erp-db -> erp-app -> web-shop
```

Writing dependencies down **before** an incident (during preparation) avoids discovering at 4 a.m. that the ERP can't start without DNS.

## Common mistakes

- **Wiping the first infected laptop** and declaring victory while the attacker is on ten other machines.
- **Resetting passwords before removing the attacker's access**, letting them capture the new ones.
- **Restoring infected backups.**
- **Forgetting cloud and SaaS persistence** (OAuth apps, access keys, mailbox rules).
- **Returning to normal without extra monitoring.**

## Try it

An attacker has had access for three weeks via a compromised VPN account and has created a second admin account. Outline containment and eradication.

Possible answer: scope first (all logons by both accounts, hosts accessed, persistence, data touched) while monitoring quietly. Then, in one coordinated action: disable both accounts and revoke VPN sessions, block attacker IPs, isolate affected hosts, remove persistence found by hunting. Reset passwords for all accounts used on affected hosts and for admins, enforce MFA on VPN, fix the original weakness (password reuse or missing MFA), rebuild compromised servers, and monitor for return.

## Summary

- Contain to stop damage while preserving evidence: isolate hosts, disable accounts and sessions, block indicators, segment networks.
- Choose immediate containment for active damage, coordinated containment for stealthy intruders, after scoping.
- Eradicate all footholds and the entry point, rebuild rather than clean, recover in dependency order and monitor for return.

## Key terms

- **Containment:** Limiting an incident's spread and impact.
- **Eradication:** Removing all attacker presence.
- **Recovery:** Restoring normal operations safely.
- **Host isolation:** Cutting a device off the network except for the EDR channel.
- **krbtgt reset:** Changing the Kerberos ticket-signing key to invalidate forged tickets.
