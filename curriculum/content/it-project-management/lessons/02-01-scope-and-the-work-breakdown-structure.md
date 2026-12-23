---
title: Scope and the work breakdown structure
module: 2
position: 1
minutes: 30
objectives:
  - Define scope and requirements
  - Build a work breakdown structure
  - Prevent scope creep
skills: [project-planning-scheduling]
sources:
  - title: "PMI: Practice Standard for Work Breakdown Structures (overview)"
    url: https://www.pmi.org/standards/work-breakdown-structures-3rd-edition
  - title: "Wikipedia: Work breakdown structure"
    url: https://en.wikipedia.org/wiki/Work_breakdown_structure
---

## Why this matters

You can't estimate, schedule or budget work you haven't defined. Unclear scope is the most common reason IT projects overrun: the team builds one thing, the users expected another, and features keep getting added. A clear scope statement and a **work breakdown structure (WBS)** are the foundation of the whole plan.

## Scope and requirements

- **Product scope**: the features and functions of what's delivered ("customers can order and pay online").
- **Project scope**: all the work needed to deliver it, including training, data migration, documentation and go-live support.
- **Requirements**: what stakeholders need, gathered through interviews, workshops, observing users and reviewing existing systems. Good requirements are clear, testable and prioritised (for example with **MoSCoW**: must, should, could, won't this time).

A **scope statement** lists deliverables, acceptance criteria, **exclusions** ("delivery tracking is out of scope") and assumptions. Exclusions prevent arguments later.

## The work breakdown structure

A WBS decomposes the total scope into smaller deliverables until each piece, a **work package**, can be estimated, assigned and tracked (often 8–80 hours of effort). It's organised around **deliverables** (nouns), not activities, and the **100% rule** applies: the children of each element add up to exactly all of its work, no more and no less.

```text
1 Online ordering
  1.1 Project management
      1.1.1 Planning   1.1.2 Status reporting   1.1.3 Closure
  1.2 Ordering web app
      1.2.1 Catalogue pages   1.2.2 Cart and checkout   1.2.3 Payment integration
  1.3 Store dashboard
      1.3.1 Order queue   1.3.2 Stock updates
  1.4 Infrastructure
      1.4.1 Hosting environment   1.4.2 Monitoring and backups
  1.5 Data migration
      1.5.1 Product catalogue import   1.5.2 Customer accounts import
  1.6 Testing and acceptance
      1.6.1 Test plan   1.6.2 User acceptance testing
  1.7 Rollout
      1.7.1 Staff training   1.7.2 Pilot in 3 stores   1.7.3 Full rollout
```

A **WBS dictionary** describes each work package: what it contains, acceptance criteria, owner and estimate. Code can check the 100% rule and totals:

```python
wbs = {
    "1.2 Ordering web app": {"1.2.1 Catalogue pages": 120, "1.2.2 Cart and checkout": 160, "1.2.3 Payment integration": 90},
    "1.3 Store dashboard": {"1.3.1 Order queue": 80, "1.3.2 Stock updates": 60},
    "1.5 Data migration": {"1.5.1 Product catalogue import": 40, "1.5.2 Customer accounts import": 50},
    "1.6 Testing and acceptance": {"1.6.1 Test plan": 24, "1.6.2 User acceptance testing": 80},
    "1.7 Rollout": {"1.7.1 Staff training": 60, "1.7.2 Pilot in 3 stores": 40, "1.7.3 Full rollout": 120},
}
total = 0
for deliverable, packages in wbs.items():
    hours = sum(packages.values())
    total += hours
    big = [p for p, h in packages.items() if h > 80]
    print(f"{deliverable:28} {hours:4} h" + (f"   split further: {', '.join(big)}" if big else ""))
print(f"{'Total (excluding PM and infrastructure)':28} {total:4} h")
```

```text
1.2 Ordering web app          370 h   split further: 1.2.1 Catalogue pages, 1.2.2 Cart and checkout, 1.2.3 Payment integration
1.3 Store dashboard           140 h
1.5 Data migration             90 h
1.6 Testing and acceptance    104 h
1.7 Rollout                   220 h   split further: 1.7.3 Full rollout
Total (excluding PM and infrastructure)  924 h
```

Packages above the agreed size limit (80 hours here) are flagged for further decomposition so they can be estimated and tracked reliably. In agile projects, the same idea appears as epics broken into user stories.

## Scope creep and gold plating

- **Scope creep**: uncontrolled growth of scope ("while you're at it, could it also…") without matching changes to time, cost or resources.
- **Gold plating**: the team adding unrequested extras.

Prevent both with a clear scope statement and exclusions, a signed-off **scope baseline**, and a **change control process** (lesson 4.3) where every change is assessed for impact and approved or rejected. Agile projects handle change differently: the backlog changes freely, but within fixed time and capacity, so adding something means something else moves out.

## Common mistakes

- **WBS of activities** ("do analysis", "code") instead of deliverables.
- **Forgetting non-development work**: migration, training, documentation, project management, go-live support.
- **Work packages too big** to estimate or track.
- **No exclusions** in the scope statement.
- **Accepting changes informally** in corridors and chats.

## Try it

Draft the top two levels of a WBS for "Move the company's file servers to Microsoft 365 / SharePoint".

Possible answer: 1 Project management; 2 Assessment (inventory of shares and permissions, data clean-up plan); 3 Target design (site structure, permission model, retention policies); 4 Migration (tooling setup, pilot migration, wave migrations, validation); 5 Users and support (training materials, training sessions, help-desk preparation); 6 Decommissioning (read-only period, archive, server shutdown).

## Summary

- Define product and project scope, prioritised testable requirements, acceptance criteria and exclusions.
- A WBS decomposes deliverables into work packages following the 100% rule, documented in a WBS dictionary.
- Prevent scope creep and gold plating with a baseline and change control (or fixed capacity in agile).

## Key terms

- **Scope:** The work and deliverables of a project.
- **Work breakdown structure (WBS):** A hierarchical decomposition of deliverables.
- **Work package:** The lowest level of a WBS, estimated and assigned.
- **100% rule:** A WBS element's children contain all and only its work.
- **Scope creep:** Uncontrolled expansion of scope.
- **MoSCoW:** Must, should, could, won't prioritisation.
