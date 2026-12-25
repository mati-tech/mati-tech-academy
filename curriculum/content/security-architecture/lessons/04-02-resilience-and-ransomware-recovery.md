---
title: Resilience and ransomware recovery
module: 4
position: 2
minutes: 35
objectives:
  - Design backups that survive attackers
  - Plan recovery of identity and core services
  - Test recovery against realistic scenarios
skills: [security-architecture-design]
sources:
  - title: "CISA: #StopRansomware guide"
    url: https://www.cisa.gov/stopransomware/ransomware-guide
  - title: "NIST IR 8374: Ransomware risk management (Cybersecurity Framework profile)"
    url: https://csrc.nist.gov/pubs/ir/8374/final
  - title: "UK NCSC: Principles for ransomware-resistant cloud backups"
    url: https://www.ncsc.gov.uk/blog-post/principles-for-ransomware-resistant-cloud-backups
---

## Why this matters

Modern ransomware groups don't just encrypt servers; they spend days inside the network first, steal data, find the backup system and delete or encrypt backups, then compromise the directory so the victim can't log in to restore anything. Organisations with backups that weren't designed for an attacker in the network discover this at the worst moment. Recovery capability is now a central part of security architecture, not just an operations concern.

## Backups attackers can't destroy

- **3-2-1-1-0**: 3 copies, on 2 types of media, 1 off-site, 1 **offline or immutable**, 0 errors in restore tests.
- **Immutability**: object lock / WORM storage with retention that even administrators can't shorten; tape or offline copies.
- **Separate identity**: the backup system's administration uses separate accounts and MFA, not domain admin; ideally a separate authentication domain, so compromising the main directory doesn't give control of backups.
- **Network isolation**: backup infrastructure in its own zone; backup servers pull data rather than production pushing with write access to backups.
- **Monitoring**: alerts on deletion attempts, retention changes, unusual backup volumes (data being encrypted often shows as sudden change rates).

## Recovering in the right order

After a ransomware attack, you can't restore everything at once, and you mustn't restore the attacker along with your data. Plan:

1. **Clean recovery environment** (isolated network, known-good build images, separate admin workstations).
2. **Identity first**: rebuild or restore directory services and identity providers from known-good backups, reset privileged credentials (including krbtgt twice for AD), revoke tokens.
3. **Core infrastructure**: DNS, DHCP, PKI, key management, networking, security tooling (so you can see what's happening).
4. **Critical business services** in priority order from the business impact analysis (GRC course lesson 5.1), with their dependencies.
5. **Everything else**.

Scan restored systems, check backups for persistence (attackers may have been present for weeks, so backups from that period may contain backdoors), and restore from points before the intrusion where possible.

## Recovery estimates

Architects estimate recovery time from restore throughput to check whether RTOs are achievable:

```python
systems = [  # name, priority, data TB, depends on
    ("Active Directory + IdP", 1, 0.2, []),
    ("DNS/DHCP/PKI", 1, 0.05, ["Active Directory + IdP"]),
    ("ERP database", 2, 6.0, ["Active Directory + IdP", "DNS/DHCP/PKI"]),
    ("Order website", 2, 0.8, ["ERP database"]),
    ("File shares", 3, 40.0, ["Active Directory + IdP"]),
    ("Email archive", 4, 25.0, ["Active Directory + IdP"]),
]
throughput_tb_per_hour = 2.0          # measured in the last restore test
verification_hours = {1: 6, 2: 4, 3: 2, 4: 2}   # rebuild, scanning and checks per priority
clock = 0.0
finish = {}
for name, prio, tb, deps in sorted(systems, key=lambda s: s[1]):
    start = max([finish[d] for d in deps] + [clock if prio > 1 else 0])
    hours = tb / throughput_tb_per_hour + verification_hours[prio]
    finish[name] = start + hours
    clock = max(clock, finish[name]) if prio == 1 else clock
    print(f"P{prio} {name:24} starts {start:5.1f} h  done {finish[name]:5.1f} h")
print(f"\neverything back after about {max(finish.values()):.0f} hours ({max(finish.values()) / 24:.1f} days)")
```

```text
P1 Active Directory + IdP   starts   0.0 h  done   6.1 h
P1 DNS/DHCP/PKI             starts   6.1 h  done  12.1 h
P2 ERP database             starts  12.1 h  done  19.1 h
P2 Order website            starts  19.1 h  done  23.5 h
P3 File shares              starts  12.1 h  done  34.1 h
P4 Email archive            starts  12.1 h  done  26.6 h

everything back after about 34 hours (1.4 days)
```

If the order website's RTO is 24 hours, this plan works only if the steps go as tested; file shares and the email archive take much longer. Options: faster restore targets, keeping file shares in a service with point-in-time recovery, or accepting a longer recovery for lower tiers. Without a test, the throughput number is a guess.

## Testing

- Regular restore tests of real systems, timing included.
- Full scenario exercises: "the directory and backups server are compromised; what now?" with IT, security, business owners, legal and communications.
- Offline copies of recovery runbooks and contact lists (the wiki may be encrypted too).
- Decide ahead of time who decides about ransom demands, regulators and customer notification (with legal advice and law enforcement contact).

## Common mistakes

- **Backups joined to the production domain** with the same admin accounts.
- **No immutable or offline copy.**
- **Restoring compromised systems** with the attacker's persistence.
- **Never testing full-scale recovery.**
- **Forgetting identity** as the first dependency.

## Try it

Review this backup design: "Nightly backups to a NAS in the server room; the backup server is domain-joined and managed by domain admins; weekly copy to cloud storage using an access key stored on the backup server." List the weaknesses and fixes.

Possible answer: weaknesses: domain-joined backup server with domain admins (a compromised domain gives control of backups); NAS in the same location and network (encrypted or destroyed along with production); cloud copy uses a key on the backup server, so an attacker can delete cloud copies too; no immutability; no mention of tests. Fixes: separate backup admin identities with MFA, not domain-joined (or a separate domain); backup network zone; immutable cloud storage with object lock and a retention period the backup key can't change, or offline copies; alerts on deletion and retention changes; regular restore tests with measured times.

## Summary

- Design backups for an attacker already inside: 3-2-1-1-0, immutability, separate identity, isolation and monitoring.
- Recover in order: clean environment, identity, core infrastructure, critical services, the rest; avoid restoring persistence.
- Estimate and test recovery times against RTOs, and rehearse full scenarios including decisions and communications.

## Key terms

- **Immutable backup:** A backup that can't be changed or deleted until its retention expires.
- **3-2-1-1-0:** A backup rule including an immutable/offline copy and zero restore errors.
- **Clean room recovery:** Restoring into an isolated, trusted environment.
- **Persistence:** Mechanisms attackers use to keep access.
- **RTO / RPO:** Recovery time objective / recovery point objective.
