---
title: Documenting and running services
module: 6
position: 2
minutes: 35
objectives:
  - Document services, dependencies and runbooks
  - Plan changes safely
  - Secure network services
skills: [network-service-operations]
sources:
  - title: "NetBox documentation"
    url: https://netboxlabs.com/docs/netbox/
  - title: "CIS Critical Security Controls"
    url: https://www.cisecurity.org/controls
  - title: "Google SRE workbook: on-call and runbooks"
    url: https://sre.google/workbook/on-call/
---

## Why this matters

Networks that only one person understands are fragile: when that person is on holiday, a simple outage becomes a long one. Documentation, dependency maps and runbooks turn tribal knowledge into something the whole team can use at 3 a.m. Careful change practices prevent many incidents in the first place, and basic security hygiene keeps the services you run from becoming the attacker's way in.

## What to document

- **Inventory and addressing**: devices, IP plans, VLANs, circuits (NetBox, phpIPAM, or a well-kept CMDB).
- **Service records**: for each service (DNS, DHCP, NTP, proxy, mail, VPN, file shares): purpose, servers, ports, configuration location (ideally in Git), owners, dependencies, backups, monitoring, contacts for vendors and providers.
- **Diagrams**: physical and logical topology, data flows, kept current (generated from the source of truth where possible).
- **Runbooks**: for each alert and common task, numbered steps with commands and expected results.
- **Change history** and incident postmortems.

## Dependency maps

Recording dependencies lets you answer "if this fails, what breaks?", both for planning changes and for reading alerts:

```python
deps = {
    "crm (web)":          ["reverse proxy", "crm app servers"],
    "reverse proxy":      ["dns", "tls certificates", "core network"],
    "crm app servers":    ["postgres", "ldap/ad", "core network"],
    "postgres":           ["storage", "core network"],
    "ldap/ad":            ["dns", "ntp", "core network"],
    "email":              ["dns", "ldap/ad", "tls certificates", "internet link"],
    "vpn":                ["ldap/ad", "internet link", "dns"],
    "file shares":        ["ldap/ad", "dns", "storage"],
    "dns":                ["core network"], "ntp": ["core network"], "storage": ["core network"],
    "tls certificates": [], "core network": [], "internet link": ["core network"],
}

def impacted_by(component):
    hit, changed = set(), True
    while changed:
        changed = False
        for svc, needs in deps.items():
            if svc not in hit and (component in needs or hit & set(needs)):
                hit.add(svc); changed = True
    return sorted(hit)

for failing in ["ntp", "dns", "storage", "tls certificates"]:
    print(f"{failing:17} -> {', '.join(impacted_by(failing))}")
```

```text
ntp               -> crm (web), crm app servers, email, file shares, ldap/ad, vpn
dns               -> crm (web), crm app servers, email, file shares, ldap/ad, reverse proxy, vpn
storage           -> crm (web), crm app servers, file shares, postgres
tls certificates  -> crm (web), email, reverse proxy
```

An NTP failure reaches the CRM, email, VPN and file shares through Active Directory, which is exactly the kind of non-obvious chain that a map makes visible (and that case 1 in lesson 6.1 showed). Monitoring tools use the same idea to suppress alerts for dependent services.

## Changing services safely

- **Plan**: what, why, risk, test steps, rollback, communication; peer review for non-trivial changes.
- **Configuration as code**: keep configs (nginx, DNS zones, DHCP, firewall rules) in Git, review diffs, deploy with automation (Ansible), validate before applying (`nginx -t`, `named-checkzone`, `kea-dhcp4 -t`, `sshd -t`).
- **Small steps**: one server, one site, one zone at a time; watch monitoring between steps.
- **Change windows** for risky changes, with someone able to roll back.
- **Lower TTLs before DNS migrations**, keep old services running during transitions, and verify from the user's perspective.

## Securing network services

- **Patch** internet-facing services first (VPN gateways, mail servers, web servers, SSH).
- **Minimise exposure**: only necessary ports, management interfaces on a separate network, no SMB/RDP/databases to the internet.
- **Encrypt** (TLS for web and mail, SMB encryption, SSH; DNSSEC for public zones where feasible).
- **Authenticate** strongly (keys for SSH, MFA for VPN and admin interfaces).
- **Restrict** recursion on DNS servers, relaying on mail servers, forwarding on SSH bastions, and DHCP with snooping.
- **Log and monitor** (lessons 5.1, 5.2) and back up configurations.

## Common mistakes

- **Documentation written once** and never updated.
- **Diagrams that don't match reality.**
- **Runbooks too vague** ("check the server").
- **Unreviewed changes** made directly on production devices.
- **Management interfaces reachable from user networks or the internet.**

## Try it

You're taking over the network services of a 400-person company with no documentation. What do you do in your first month?

Possible answer: week 1: discover and inventory (scan the address space, export DHCP scopes and DNS zones, list servers and their listening services with `ss`/netstat, collect device configs), set up config backups; week 2: draw logical diagrams and a dependency map, identify owners and providers; week 3: put configs into Git, write runbooks for the top alerts and common tasks, check monitoring coverage (DNS, DHCP pools, certificates, VPN, internet link); week 4: security review (exposed ports, patch levels, management access, default credentials) and a prioritised improvement plan.

## Summary

- Document inventory, addressing, service records, diagrams, runbooks, changes and postmortems in a maintained source of truth.
- Dependency maps reveal what a failure affects and drive alert suppression and change planning.
- Change safely with plans, configuration as code, validation, small steps and rollbacks; secure services by patching, minimising exposure, encrypting, authenticating, restricting and monitoring.

## Key terms

- **Source of truth:** The authoritative record of infrastructure (for example NetBox).
- **Dependency map:** A record of which services rely on which.
- **Runbook:** Step-by-step operating instructions.
- **Configuration as code:** Managing configurations as version-controlled files.
- **Attack surface:** The services and interfaces exposed to attackers.
