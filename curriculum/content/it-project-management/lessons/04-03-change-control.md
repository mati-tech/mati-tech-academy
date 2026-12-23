---
title: Change control
module: 4
position: 3
minutes: 30
objectives:
  - Run a change control process
  - Assess change impact
  - Manage configuration and baselines
skills: [project-control-risk]
sources:
  - title: "Wikipedia: Change control"
    url: https://en.wikipedia.org/wiki/Change_control
  - title: "ITIL 4: Change enablement (overview)"
    url: https://www.axelos.com/certifications/itil-service-management
---

## Why this matters

Change is normal: users learn what they need, regulations change, technical surprises appear. Unmanaged change is what kills projects: small requests accumulate until the schedule and budget are fiction. Change control doesn't block change; it makes the **cost** of each change visible so the right people can decide.

## Baselines

Once approved, the scope, schedule and cost plans become **baselines**. Progress is measured against them, and they change only through approved change requests. Without baselines, you can't tell whether the project is late or the target moved.

## The change control process

1. **Request**: anyone can raise a **change request** (CR) describing what and why.
2. **Log**: record it in a change log with a number and status.
3. **Assess impact**: on scope, schedule (does it touch the critical path?), cost, quality, risk, resources and other projects.
4. **Decide**: the authority depends on size, for example the PM within agreed tolerances, otherwise the **change control board** (CCB) or the sponsor. Options: approve, reject, defer, or approve a cheaper alternative.
5. **Implement and update**: update baselines, plans and documents; communicate the decision.

```python
tolerance = {"days": 3, "cost": 200_000}                    # PM can approve within these
change_requests = [
    ("CR-07", "Add SBP payment method", 6, 450_000, "high", True),
    ("CR-08", "Change button colours", 0.5, 15_000, "low", False),
    ("CR-09", "Export orders to the accounting system nightly", 4, 260_000, "medium", True),
    ("CR-10", "Rename report column", 0.2, 5_000, "low", False),
]
for cr, title, days, cost, value, critical_path in change_requests:
    schedule_hit = days if critical_path else 0
    within = schedule_hit <= tolerance["days"] and cost <= tolerance["cost"]
    route = "PM decides" if within else "change control board"
    print(f"{cr} {title:48} +{days:>4} d (critical path: {'yes' if critical_path else 'no '}), "
          f"+{cost:>8,} RUB, value {value:6} -> {route}")
```

```text
CR-07 Add SBP payment method                           +   6 d (critical path: yes), + 450,000 RUB, value high   -> change control board
CR-08 Change button colours                            + 0.5 d (critical path: no ), +  15,000 RUB, value low    -> PM decides
CR-09 Export orders to the accounting system nightly   +   4 d (critical path: yes), + 260,000 RUB, value medium -> change control board
CR-10 Rename report column                             + 0.2 d (critical path: no ), +   5,000 RUB, value low    -> PM decides
```

Each decision should consider the **value**: adding SBP (the Russian Faster Payments System) may be worth a week if many customers want it. Options often include doing it **after launch** in a second release.

## Change control in agile projects

In agile projects, the product backlog absorbs change continuously: the product owner reorders it each sprint, but time and team capacity stay fixed, so adding an item means another moves down. Change control still applies to **fixed constraints**: contract scope, budget, release dates and regulatory commitments.

## Configuration management

Configuration management keeps track of **versions** of deliverables: requirements documents, designs, code (Git), infrastructure configuration (infrastructure as code), and environments. It answers "which version of the requirements did the vendor build against?" and "what exactly is in release 1.3?". In operations, ITIL **change enablement** governs changes to live systems (standard, normal and emergency changes), and projects hand their go-live over to it.

## Common mistakes

- **No baseline**, so every change is invisible.
- **Approving changes without impact assessment.**
- **Changes negotiated directly between users and developers.**
- **Change control so heavy** that even trivial fixes take weeks.
- **Forgetting to update the plan** after approving a change.

## Try it

A sales director asks to add a loyalty-points feature two weeks before the planned launch. How do you respond?

Possible answer: acknowledge the request and log it as a change request; assess impact with the team (estimate, effect on the critical path and testing, risk to the launch date); present options to the sponsor or CCB: delay the launch, launch on time and add loyalty points in release 2, or drop another feature to make room. Let the decision-makers choose with the trade-offs visible.

## Summary

- Baselines for scope, schedule and cost make change visible; they change only through approved requests.
- Change control: request, log, assess impact, decide at the right level, implement and update.
- Agile backlogs absorb change within fixed capacity; configuration management tracks versions of everything.

## Key terms

- **Baseline:** The approved version of a plan used to measure progress.
- **Change request:** A formal proposal to change a baseline.
- **Change control board (CCB):** The group that approves significant changes.
- **Impact assessment:** Analysis of a change's effect on the project.
- **Configuration management:** Tracking versions of deliverables and systems.
