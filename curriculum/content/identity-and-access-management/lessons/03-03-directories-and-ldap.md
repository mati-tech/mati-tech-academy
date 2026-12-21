---
title: Directories and LDAP
module: 3
position: 3
minutes: 30
objectives:
  - Describe directory services such as Active Directory and Entra ID
  - Query a directory with LDAP
  - Explain Kerberos at a high level
skills: [identity-security-operations]
sources:
  - title: "RFC 4511: LDAP protocol"
    url: https://datatracker.ietf.org/doc/html/rfc4511
  - title: "RFC 4515: LDAP search filters"
    url: https://datatracker.ietf.org/doc/html/rfc4515
  - title: "Microsoft: Kerberos authentication overview"
    url: https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview
---

## Why this matters

Most organisations keep their users, groups and computers in a **directory**. In companies running Windows that's usually **Active Directory** (AD), often synchronised to **Microsoft Entra ID** in the cloud; Linux shops use OpenLDAP or FreeIPA. Applications look up users and group memberships there, and attackers who take over the directory own the company.

## What a directory stores

A directory is a hierarchical database optimised for reading. Each entry has a **distinguished name (DN)** showing its place in the tree:

```text
CN=Anna Petrova,OU=Finance,OU=Staff,DC=corp,DC=example,DC=com
```

`DC` parts are domain components, `OU` organisational units (folders for delegation and policy) and `CN` the common name. Entries have **object classes** (user, group, computer) and **attributes** (`mail`, `sAMAccountName`, `memberOf`, `userAccountControl`).

## LDAP

**LDAP** is the protocol for querying and changing directories (port 389, or 636 for LDAPS). Operations include **bind** (authenticate), **search**, add, modify and delete. Searches take a base DN, a scope and a **filter** in prefix notation:

| Filter | Meaning |
|---|---|
| `(mail=anna@example.com)` | Exact match |
| `(&(objectClass=user)(department=Finance))` | AND |
| `(\|(title=Manager)(title=Director))` | OR |
| `(!(userAccountControl:1.2.840.113556.1.4.803:=2))` | AD: account not disabled |
| `(memberOf=CN=VPN Users,OU=Groups,DC=corp,DC=example,DC=com)` | Direct group member |

From a shell:

```text
ldapsearch -H ldaps://dc1.corp.example.com -D "svc-app@corp.example.com" -W \
  -b "OU=Staff,DC=corp,DC=example,DC=com" "(&(objectClass=user)(department=Finance))" mail
```

Groups can contain groups, so effective membership needs **recursive** resolution:

```python
groups = {
    "VPN Users": ["Finance", "IT"],
    "Finance": ["anna", "Finance Managers"],
    "Finance Managers": ["oleg"],
    "IT": ["ivan"],
    "Domain Admins": ["ivan", "svc-legacy"],
}

def members(group, seen=None):
    seen = seen or set()
    result = set()
    for m in groups.get(group, []):
        if m in groups:
            if m not in seen:                     # guard against circular nesting
                seen.add(m)
                result |= members(m, seen)
        else:
            result.add(m)
    return result

def groups_of(user):
    return sorted(g for g in groups if user in members(g))

print("VPN Users effectively contains:", sorted(members("VPN Users")))
print("oleg is in:", groups_of("oleg"))
print("Domain Admins:", sorted(members("Domain Admins")), "<- review every member")
```

```text
VPN Users effectively contains: ['anna', 'ivan', 'oleg']
oleg is in: ['Finance', 'Finance Managers', 'VPN Users']
Domain Admins: ['ivan', 'svc-legacy'] <- review every member
```

Nesting is convenient but hides access: Oleg reaches the VPN through two levels of groups. Membership of privileged groups such as **Domain Admins** must be tiny and reviewed often.

## Kerberos in one paragraph

On an AD network, users mostly authenticate with **Kerberos**, not by sending passwords to each server. At login the client proves knowledge of the password to the **Key Distribution Center** (on the domain controller) and gets a **ticket-granting ticket (TGT)**. To reach a service, it presents the TGT and receives a **service ticket** encrypted with that service account's key. The service decrypts it and trusts the user. Tickets expire (typically 10 hours) and clocks must be in sync. Weaknesses in how service accounts and tickets are handled lead to attacks such as **Kerberoasting** and **pass-the-ticket** (module 6).

## Directories in the cloud

**Entra ID** (formerly Azure AD) isn't LDAP-based: apps use OIDC, SAML and the Microsoft Graph API. Hybrid companies sync on-premises AD to Entra ID, so a compromise on either side can affect both.

## Common mistakes

- **Plain LDAP on port 389** with simple binds sending passwords unencrypted. Use LDAPS or StartTLS.
- **Building filters from user input** without escaping, allowing **LDAP injection**.
- **Applications binding with a Domain Admin account.** Use a read-only service account.
- **Deep or circular group nesting** nobody understands.
- **Unreviewed privileged groups.**

## Try it

Write an LDAP filter for enabled users in the Sales department who have an email address.

Possible answer: `(&(objectClass=user)(department=Sales)(mail=*)(!(userAccountControl:1.2.840.113556.1.4.803:=2)))`.

## Summary

- Directories store users, groups and computers in a tree of DNs with attributes; AD and Entra ID dominate workplaces.
- LDAP searches use prefix filters; resolve nested groups to see real access, and use encrypted, least-privilege binds.
- Kerberos issues tickets from the domain controller so passwords aren't sent to each service.

## Key terms

- **Directory service:** A hierarchical store of identities and resources.
- **Distinguished name (DN):** The full path of an entry in a directory.
- **LDAP:** Lightweight Directory Access Protocol.
- **Bind:** Authenticating to an LDAP server.
- **Kerberos:** A ticket-based network authentication protocol.
- **TGT:** Ticket-granting ticket, used to obtain service tickets.
