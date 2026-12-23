---
title: Requests and change enablement
module: 4
position: 3
minutes: 30
objectives:
  - Fulfil standard requests with catalogues
  - Understand change types and approval
  - Link changes to incidents
skills: [itsm-processes]
sources:
  - title: "Atlassian: Change management"
    url: https://www.atlassian.com/itsm/change-management
  - title: "DORA research: change approval and delivery performance"
    url: https://dora.dev/
  - title: "Wikipedia: Change management (ITSM)"
    url: https://en.wikipedia.org/wiki/Change_management_(ITSM)
---

## Why this matters

Many contacts aren't failures but requests: access, software, equipment, onboarding. Handling them through a clear **service catalogue** makes them fast and consistent. Changes, meanwhile, are the most common cause of incidents, so **change enablement** balances speed with safety: low-risk changes should flow quickly; risky ones deserve scrutiny.

## Service request management

- A **service catalogue** lists what users can request: "New starter setup", "Access to a shared folder", "Software installation", "Mobile phone", "Guest Wi-Fi for visitors", with descriptions, who can request, approvals, cost and expected delivery time.
- Each catalogue item has a **standard workflow**: form fields (what's needed), approvals (manager, data owner, budget), tasks for teams (procurement, identity, desktop), and notifications.
- **Automate** what's repeatable: account creation from HR data, group membership after approval, software deployment from a self-service software centre.
- Measure **fulfilment time** and satisfaction per item.

Onboarding example: HR creates the hire in the HR system → ticket created automatically 5 days before start → tasks: account and mailbox (identity), laptop from stock with standard image (desktop), access per role template (identity, after manager approval), badge (facilities) → manager gets a checklist → day one, the new hire signs in.

## Change enablement

A **change** is adding, modifying or removing anything that could affect services. ITIL 4 distinguishes:

| Type | What | Approval |
|---|---|---|
| **Standard** | Low-risk, pre-authorised, repeatable (adding a printer, deploying an approved app version via the pipeline) | Pre-approved; just log it |
| **Normal** | Needs assessment and authorisation (firewall rule changes, database upgrades) | Change authority by risk: team lead, peer review, or change advisory board (CAB) for high risk |
| **Emergency** | Must be done as soon as possible (security patch for an exploited vulnerability, fix for a major incident) | Expedited authorisation, documented afterwards |

A change record includes: description and reason, affected CIs and services, risk and impact assessment, implementation plan, **test plan**, **rollback plan**, schedule (maintenance window), communication, and post-implementation review.

DevOps research (DORA) found that heavy external approval boards don't reduce failures and slow delivery; effective organisations use **peer review, automated testing and deployment pipelines**, with standard changes for routine work and lightweight approval proportional to risk.

## The service desk's role

- Check the **change calendar** when incidents arrive: "Did something change at 09:00?" Link incidents to the change that caused them.
- Know about **planned changes** and outages so you can answer users ("Email maintenance tonight 22:00–23:00").
- Raise standard changes for routine work within the desk's authority.
- Feed back when changes cause problems; failed changes should be reviewed.

## Common mistakes

- **Requests handled as free-text emails** with no catalogue.
- **Every change through the CAB**, slowing everything and encouraging people to bypass the process.
- **No rollback plan.**
- **Changes not visible to the desk**, so incidents aren't connected to them.
- **Emergency changes as a habit** to skip assessment.

## Try it

Design the catalogue item "Access to a shared folder".

Possible answer: form: requester, user needing access (defaults to requester), folder path (from a list), access level (read or modify), business reason, end date (optional for contractors). Workflow: approval by the folder's data owner (from the CMDB or a groups registry), then automatic addition to the corresponding AD/Entra group; notification to the user; target 1 business day; quarterly access review by the data owner. It's effectively a standard change once approved.

## Summary

- Service requests are fulfilled through a catalogue with forms, approvals, tasks and automation; onboarding is a classic example.
- Changes are standard (pre-authorised), normal (assessed by risk) or emergency (expedited), with test and rollback plans.
- Proportionate, automated change control works better than heavy boards; the desk links incidents to changes and communicates planned work.

## Key terms

- **Service catalogue:** A list of services and requestable items.
- **Fulfilment:** Delivering what a service request asked for.
- **Change:** Adding, modifying or removing anything that could affect services.
- **Standard / normal / emergency change:** Pre-authorised / assessed / expedited changes.
- **CAB:** Change advisory board.
- **Rollback plan:** How to undo a change if it fails.
