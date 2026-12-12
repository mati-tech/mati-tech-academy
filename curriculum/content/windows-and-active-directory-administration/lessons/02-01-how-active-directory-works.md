---
title: How Active Directory works
module: 2
position: 1
minutes: 30
objectives:
  - Explain domains, trees, forests and trusts
  - Describe domain controllers, the database and replication
  - Explain why Active Directory depends on DNS
  - Name the FSMO roles and the global catalog
skills: [active-directory]
sources:
  - title: "Microsoft Learn: Active Directory Domain Services overview"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview
  - title: "Microsoft Learn: FSMO roles"
    url: https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/fsmo-roles
  - title: "Microsoft Learn: How DNS support for Active Directory works"
    url: https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc759550(v=ws.10)
---

## Why this matters

Without a directory, each computer has its own local accounts: 200 staff × 200 PCs is a nightmare of passwords, and leavers keep access. **Active Directory Domain Services (AD DS)** gives everyone one account that works on any domain computer, lets administrators control all computers from one place, and lets you remove access instantly. Understanding its structure prevents the design mistakes that are hard to undo.

## The logical structure

- **Domain:** a boundary for administration and replication with a DNS name, such as `academy.local` or better `corp.mati-tech.info`. Contains users, groups, computers and policies.
- **Organisational units (OUs):** folders inside a domain for organising objects, applying Group Policy and delegating administration (lesson 2.3).
- **Tree:** domains sharing a contiguous namespace (`corp.example.org`, `kabul.corp.example.org`).
- **Forest:** one or more trees sharing a schema, configuration and global catalog. The forest is the **security boundary**: administrators of the forest root can control every domain.
- **Trusts:** let users from one domain or forest access resources in another. Domains in a forest trust each other automatically.

Most organisations need **one forest with one domain**. Add domains or forests only for strong reasons (legal separation, an acquired company during migration).

**Naming:** use a subdomain of a domain you own (`ad.mati-tech.info` or `corp.example.org`), not `.local` (which conflicts with multicast DNS) or your public website name exactly.

## Objects and the schema

Everything in AD is an **object** (user, group, computer, OU, printer) with **attributes** (name, email, manager, last logon). The **schema** defines which object classes and attributes exist. Each object has a **distinguished name (DN)**:

```text
CN=Sara Ahmadi,OU=Teachers,OU=Staff,DC=corp,DC=mati-tech,DC=info
```

and a unique, unchanging **SID** (security identifier) used in permissions. Renaming a user keeps the SID; deleting and re-creating gives a new one, so the new account doesn't get the old permissions.

## Domain controllers and replication

A **domain controller (DC)** is a server running AD DS that holds a copy of the directory database (`NTDS.dit`) and answers sign-in requests. Every domain should have **at least two DCs** so sign-in keeps working if one fails.

Changes made on any DC **replicate** to the others (multi-master). Within a site replication happens within seconds; between **sites** (locations defined by IP subnets) it's scheduled and compressed, and clients prefer DCs in their own site. A **read-only domain controller (RODC)** suits branch offices with weak physical security.

## Why DNS is essential

Clients find domain controllers through DNS **SRV records** such as `_ldap._tcp.dc._msdcs.corp.mati-tech.info`. If a computer uses the wrong DNS server (for example a public resolver like 8.8.8.8), it can't find the DCs: domain join fails, sign-in is slow, Group Policy doesn't apply.

Rule: **domain members use only the domain's DNS servers** (usually the DCs). Those DNS servers forward other queries to the internet.

## FSMO roles and the global catalog

Most changes can happen on any DC, but five tasks have a single owner, the **Flexible Single Master Operation (FSMO)** roles:

| Role | Scope | Does |
| --- | --- | --- |
| Schema master | Forest | Schema changes |
| Domain naming master | Forest | Adding and removing domains |
| RID master | Domain | Hands out pools of IDs for new SIDs |
| PDC emulator | Domain | Password changes priority, account lockouts, **time source** for the domain |
| Infrastructure master | Domain | Cross-domain references |

```powershell
netdom query fsmo
Get-ADDomain | Select-Object PDCEmulator, RIDMaster, InfrastructureMaster
Get-ADForest | Select-Object SchemaMaster, DomainNamingMaster
```

The **global catalog** is a partial copy of every object in the forest, used for searches and sign-in; by default every DC is a global catalog server.

**Time matters:** Kerberos sign-in fails if clocks differ by more than 5 minutes. The PDC emulator of the forest root should sync with a reliable external time source; everything else syncs from the domain hierarchy.

## Common mistakes

- **Only one domain controller.**
- **Clients or DCs using public DNS servers** directly.
- **`.local` or a name you don't own** as the domain name.
- **Many domains "for organisation"** when OUs would do.

## Try it

1. A new laptop can't join the domain: "An Active Directory Domain Controller for the domain could not be contacted." It gets its DNS server from the home router. What's wrong?
2. You need to separate the finance department's administration from HR's. New domain, or OUs?

Possible answers: 1. It can't find the DC's SRV records because it isn't using the domain DNS servers; point its DNS to the DCs (or connect it to the corporate network/VPN where DHCP gives the right DNS). 2. OUs with delegated permissions and separate Group Policy; a separate domain adds complexity and isn't a security boundary anyway (the forest is).

## Summary

- A forest contains domains; the forest is the security boundary; most organisations need one domain.
- Domain controllers hold and replicate the directory; have at least two per domain.
- AD relies on DNS SRV records, so members must use the domain DNS servers.
- Five FSMO roles have single owners; the PDC emulator is also the domain's time source; time skew breaks Kerberos.

## Key terms

- **Domain / forest:** An administrative and replication boundary / the top-level container and security boundary.
- **Domain controller:** A server holding a copy of the AD database and authenticating users.
- **SID:** A unique security identifier for each account and group.
- **Site:** A set of well-connected IP subnets used to optimise replication and sign-in.
- **FSMO roles:** Operations performed by a single domain controller.
- **Global catalog:** A searchable partial copy of all objects in the forest.
