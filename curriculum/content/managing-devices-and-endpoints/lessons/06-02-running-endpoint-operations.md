---
title: Running endpoint operations
module: 6
position: 2
minutes: 30
objectives:
  - Plan changes and pilots for the fleet
  - Measure the endpoint service
  - Plan migrations and tool changes
skills: [endpoint-provisioning-configuration, patch-application-management, endpoint-security-compliance]
sources:
  - title: "Microsoft Learn: Intune multiple administrative approval"
    url: https://learn.microsoft.com/en-us/mem/intune/fundamentals/multi-admin-approval
  - title: "Microsoft Learn: Role-based access control with Intune"
    url: https://learn.microsoft.com/en-us/mem/intune/fundamentals/role-based-access-control
  - title: "Wikipedia: ITIL (change enablement)"
    url: https://en.wikipedia.org/wiki/ITIL
---

## Why this matters

An endpoint management console is one of the most powerful systems in an organisation: one click can wipe every laptop, push software to every device or break sign-in for everyone. In 2024 a faulty security update crashed about 8.5 million Windows machines worldwide, and attackers have used stolen MDM admin accounts to wipe fleets. Running endpoint operations well means controlled changes, protected admin access, measured service quality and well-planned migrations.

## Controlled changes

- **Rings for everything**: policies, apps, scripts, updates and configuration changes go test → pilot → early → broad, just like patches (lesson 3.2).
- **Change records** for significant changes: what, why, scope, rollback plan, pilot results, communication.
- **Standard changes** for routine, low-risk work (monthly patch rings, adding an app to the portal) to avoid bureaucracy.
- **Freeze periods** around critical business events (financial year end, major launches).
- **Communication**: tell users what changes, when, and what they need to do.

## Protecting the console

- **Role-based access control (RBAC)**: tier 1 can sync and view; only the endpoint team can change policies; very few can wipe.
- **Scope tags** so regional admins manage only their devices.
- **Multiple administrative approval** for destructive or wide actions (wipe, scripts, app deployment to all devices).
- **Privileged accounts** separate from daily accounts, with phishing-resistant MFA and just-in-time activation (PIM).
- **Audit logs** monitored, with alerts on bulk wipes, new admins and policy changes outside change windows.

## Measuring the service

| Area | Example measures |
|---|---|
| Coverage | Share of known devices managed, encrypted, with EDR |
| Security | Compliance rate; patch compliance at day 14/28; critical vulnerability exposure |
| Provisioning | New device setup success rate and median time |
| Reliability | Crashes per device; boot and sign-in times |
| Support | Endpoint-related tickets per 100 devices; resolution times |
| Experience | User satisfaction after provisioning and after major changes |
| Cost | Cost per device per year (tools, staff, hardware lifecycle) |

Review monthly with trends and actions (lesson 5.1), and agree targets with management and security.

## Migrations and tool changes

Organisations change tools (Configuration Manager → Intune, one UEM to another, or to domestic products for regulatory reasons). Plan like any project:

1. **Inventory** current policies, apps, scripts and integrations; decide what to keep, change or drop.
2. **Map** each to the new tool; rebuild rather than blindly copy.
3. **Pilot** with IT, then departments; run both tools in parallel only where the platform supports it (co-management) and avoid conflicts.
4. **Migrate in waves**, re-enrolling or resetting devices as needed, with user communication and support.
5. **Decommission** the old tool, its agents and its servers; update documentation and runbooks.

## Common mistakes

- **Broad assignments without pilots.**
- **Too many global administrators** in the console.
- **No audit log monitoring**, so a malicious wipe is noticed only by users.
- **Measuring only security**, ignoring user experience.
- **Big-bang migrations** with no rollback.

## Try it

Your 4-person endpoint team manages 3,000 devices; all four are global admins and changes go straight to all devices. Propose three improvements for the next quarter.

Possible answer: (1) RBAC: create roles (help desk read/sync, endpoint engineer for policies and apps, two named admins for destructive actions), separate privileged accounts with phishing-resistant MFA and PIM, and multiple administrative approval for wipes and scripts; (2) rings: define test, pilot (IT + department champions), early and broad groups and require every policy/app change to pass through them, with a short change record; (3) a monthly service report with coverage, compliance, provisioning time, crash rate and tickets per 100 devices, plus alerts on audit log events such as bulk wipes.

## Summary

- Control changes with rings, change records, standard changes, freezes and communication.
- Protect the console with RBAC, scope tags, multiple admin approval, privileged accounts with strong MFA and audit monitoring.
- Measure coverage, security, provisioning, reliability, support, experience and cost; run migrations as phased projects with pilots and decommissioning.

## Key terms

- **RBAC:** Role-based access control.
- **Scope tag:** A label limiting which objects an admin can see and manage.
- **Multiple administrative approval:** Requiring a second admin to approve sensitive actions.
- **Standard change:** A pre-approved, low-risk routine change.
- **Change freeze:** A period when non-urgent changes are paused.
