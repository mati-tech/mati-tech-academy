---
title: Active Directory attack paths
module: 4
position: 3
minutes: 40
objectives:
  - Describe common AD weaknesses
  - Analyse attack paths as graphs
  - Recommend tiering and fixes
skills: [pentest-discovery-exploitation, pentest-reporting]
sources:
  - title: "BloodHound documentation (SpecterOps)"
    url: https://bloodhound.specterops.io/
  - title: "Microsoft: Securing privileged access, enterprise access model"
    url: https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model
  - title: "MITRE ATT&CK: Steal or forge Kerberos tickets (T1558)"
    url: https://attack.mitre.org/techniques/T1558/
---

## Why this matters

Active Directory (AD) controls identity in most organisations: log on to a laptop, a file server or the VPN, and AD decides. Whoever controls the domain controls everything joined to it, which is why ransomware groups aim for Domain Admin. AD environments accumulate years of permissions nobody remembers granting, so there's usually a **path** from an ordinary user to domain control: a chain of group memberships, sessions and delegated rights. Internal tests map these paths so defenders can cut them.

## Common AD weaknesses

| Weakness | Why it matters |
|---|---|
| **Kerberoastable service accounts** | Any user can request a service ticket encrypted with the service account's password hash and crack it offline; weak passwords on privileged service accounts are a classic finding |
| **AS-REP roasting** | Accounts without Kerberos pre-authentication expose crackable data |
| **Admin sessions on workstations** | Credentials of admins who logged on to a compromised machine can be stolen from memory |
| **Excessive ACLs** | Rights like GenericAll, WriteDACL or ForceChangePassword over privileged objects |
| **Local admin everywhere** | Same local admin password on all machines (no LAPS) enables lateral movement |
| **AD Certificate Services misconfigurations** | Certificate templates letting users request certificates as anyone (the ESC1–ESC8 family) |
| **Legacy protocols** | NTLM relaying, SMB without signing, LLMNR/NBT-NS poisoning |

## Attack paths as graphs

**BloodHound** collects users, groups, computers, sessions and permissions (with SharpHound or similar collectors, read-only LDAP and session queries) and finds shortest paths to high-value targets in a graph. The idea fits in a few lines. The example models a small lab domain and asks the same question BloodHound does:

```python
import networkx as nx
G = nx.DiGraph()
edges = [  # (from, to, relationship), as collected from a lab domain
    ("ana@LAB", "HELPDESK@LAB", "MemberOf"),
    ("HELPDESK@LAB", "WS-042.LAB", "AdminTo"),
    ("WS-042.LAB", "svc_sql@LAB", "HasSession"),            # a service account is logged on there
    ("svc_sql@LAB", "SQL-ADMINS@LAB", "MemberOf"),
    ("SQL-ADMINS@LAB", "SRV-DB01.LAB", "AdminTo"),
    ("SRV-DB01.LAB", "it.admin@LAB", "HasSession"),
    ("it.admin@LAB", "DOMAIN ADMINS@LAB", "MemberOf"),
    ("ben@LAB", "MARKETING@LAB", "MemberOf"),
    ("HELPDESK@LAB", "ben@LAB", "ForceChangePassword"),
    ("svc_backup@LAB", "DOMAIN ADMINS@LAB", "MemberOf"),     # Kerberoastable, but no path to it here
]
for a, b, rel in edges: G.add_edge(a, b, rel=rel)
target = "DOMAIN ADMINS@LAB"
path = nx.shortest_path(G, "ana@LAB", target)
print(f"shortest path from ana to {target}: {len(path) - 1} steps")
for a, b in zip(path, path[1:]): print(f"  {a:18} --{G[a][b]['rel']}--> {b}")
users = [n for n in G if n.split("@")[0].islower() and not G.has_edge(n, target)]
print("non-admin users with a path to Domain Admins:", sorted(u for u in users if nx.has_path(G, u, target)))
fixed = G.copy(); fixed.remove_edge("SRV-DB01.LAB", "it.admin@LAB")       # the domain admin no longer logs on to SRV-DB01
print("after removing the admin session on SRV-DB01:", sorted(u for u in users if nx.has_path(fixed, u, target)) or "no paths left")
```

```text
shortest path from ana to DOMAIN ADMINS@LAB: 7 steps
  ana@LAB            --MemberOf--> HELPDESK@LAB
  HELPDESK@LAB       --AdminTo--> WS-042.LAB
  WS-042.LAB         --HasSession--> svc_sql@LAB
  svc_sql@LAB        --MemberOf--> SQL-ADMINS@LAB
  SQL-ADMINS@LAB     --AdminTo--> SRV-DB01.LAB
  SRV-DB01.LAB       --HasSession--> it.admin@LAB
  it.admin@LAB       --MemberOf--> DOMAIN ADMINS@LAB
non-admin users with a path to Domain Admins: ['ana@LAB', 'svc_sql@LAB']
after removing the admin session on SRV-DB01: no paths left
```

An ordinary help desk user reaches Domain Admins in seven steps without any software vulnerability: admin rights on a workstation where a SQL service account is logged on, whose group administers a database server where a domain admin is logged on. Removing one relationship, the domain admin's logon session on the database server (which tiering forbids, see below), breaks every path in this graph. Fixing paths, not only individual findings, is what makes AD safer.

## Recommending fixes

- **Tiering** (Microsoft's enterprise access model): Tier 0 accounts (domain admins) log on only to Tier 0 systems (domain controllers, PKI) from privileged access workstations; never to servers or workstations.
- Group Managed Service Accounts (gMSA) or long random passwords for service accounts; remove unnecessary SPNs and privileged group memberships.
- **LAPS** for unique local admin passwords; remove broad "AdminTo" grants.
- Review dangerous ACLs and AD CS templates (tools such as PingCastle, Purple Knight, Certipy for auditing).
- Disable LLMNR/NBT-NS, require SMB signing, reduce NTLM; add the Protected Users group for admins.
- Run BloodHound regularly as a defender and track the number of users with paths to Tier 0.

## Common mistakes

- **Collecting data noisily** (aggressive session enumeration) without coordinating with the SOC.
- **Reporting dozens of isolated findings** without the paths that connect them.
- **Recommending only password resets** when the structure (sessions, rights) remains.
- **Using real Domain Admin rights** beyond proving access, or making changes in AD.
- **Ignoring AD CS**, a frequent path today.

## Try it

BloodHound shows 340 of 2,000 users have a path to Domain Admins, almost all through one server where two domain admins have active sessions. What do you recommend first?

Possible answer: immediately stop domain admins logging on to that server (and any non-Tier 0 system): use separate admin accounts, log them off, and enforce logon restrictions with Group Policy (deny logon for Tier 0 accounts on lower tiers). Then reduce who has admin rights on that server, add admins to Protected Users, and re-run BloodHound to confirm the number of users with paths drops. Longer term: implement tiering and privileged access workstations.

## Summary

- AD weaknesses include Kerberoastable accounts, admin sessions, excessive ACLs, shared local admin passwords, AD CS misconfigurations and legacy protocols.
- Graph analysis (BloodHound) reveals chains from ordinary users to Domain Admins; removing the edges many paths share is the most effective fix.
- Recommend tiering, gMSA, LAPS, ACL and AD CS reviews, legacy protocol removal and regular path analysis.

## Key terms

- **Active Directory:** Microsoft's directory service for identity and access in Windows networks.
- **Kerberoasting:** Requesting service tickets to crack service account passwords offline.
- **BloodHound:** A tool mapping AD relationships as a graph to find attack paths.
- **Tiering:** Separating admin accounts and systems by privilege level.
- **LAPS:** Local Administrator Password Solution, unique local admin passwords.
