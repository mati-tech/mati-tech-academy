---
title: Closing and handover
module: 6
position: 1
minutes: 30
objectives:
  - Close a project formally
  - Hand over to operations
  - Capture lessons learned
skills: [project-stakeholder-leadership]
sources:
  - title: "AXELOS: PRINCE2 closing a project (overview)"
    url: https://www.axelos.com/certifications/propath/prince2-project-management
  - title: "ITIL 4: Service transition practices (overview)"
    url: https://www.axelos.com/certifications/itil-service-management
---

## Why this matters

Many IT projects never really end: the system goes live, the team drifts to new work, and nobody owns the support tickets, the open defects or the promised benefits. A proper close confirms acceptance, hands the system to people who will run it, releases the team and captures lessons so the next project goes better.

## Go-live and transition

Before go-live, hold a **go/no-go** meeting with clear criteria: acceptance tests passed, critical defects closed, data migrated and verified, support ready, rollback plan tested, communications sent. Then follow a **cutover plan** with hour-by-hour steps and owners, and plan **hypercare**: a period (often 2–4 weeks) when the project team gives extra support after launch.

## Handover to operations

Operations and support teams must be able to run the system without the project team. Handover includes:

- **Documentation**: architecture, configuration, runbooks (how to restart, back up, restore, deploy), known issues.
- **Access and accounts**: admin credentials in the vault, monitoring and alerting configured to the right teams.
- **Support model**: who handles first, second and third-line support; vendor contracts and SLAs; escalation contacts.
- **Training** for support staff and key users.
- **Open items**: the backlog of deferred features and known defects, with owners.

Get formal **acceptance of handover** from the operations owner.

## Closing the project

- Confirm **acceptance** of deliverables by the sponsor or client (signed acceptance documents for contracts).
- **Close contracts**: final invoices, release of retentions, return of equipment.
- **Release resources**: thank people, give feedback to their managers, celebrate.
- **Archive** project records: plans, decisions, change log, final reports.
- Write the **closure report**: objectives vs results, final schedule and cost vs baseline, quality, open issues, lessons learned, and the plan for measuring **benefits**.

```python
baseline = {"duration_weeks": 20, "cost_mrub": 9.0, "must_features": 24}
actual = {"duration_weeks": 23, "cost_mrub": 9.6, "must_features": 24}
benefits = {"order error rate": ("12%", "target <2%", "1.6% after 2 months"),
            "order processing time": ("2 days", "target same day", "4 hours")}
for k in baseline:
    change = (actual[k] - baseline[k]) / baseline[k]
    print(f"{k:16} baseline {baseline[k]:>5} actual {actual[k]:>5} ({change:+.0%})")
print()
for name, (before, target, now) in benefits.items():
    print(f"{name:22} before {before:>7} | {target:16} | now {now}")
```

```text
duration_weeks   baseline    20 actual    23 (+15%)
cost_mrub        baseline   9.0 actual   9.6 (+7%)
must_features    baseline    24 actual    24 (+0%)

order error rate       before     12% | target <2%       | now 1.6% after 2 months
order processing time  before  2 days | target same day  | now 4 hours
```

## Benefits realisation

Most benefits appear **after** the project closes (fewer errors, faster processing, more sales). Assign an owner (usually the business sponsor) to measure them at agreed points, for example 3 and 12 months after launch. This closes the loop with the business case.

## Lessons learned

Run a **retrospective** for the whole project with the team and key stakeholders: what went well, what didn't, what we'd do differently, and concrete recommendations. Store lessons where future projects will find them (a shared lessons register, templates and checklists updated), or they'll be forgotten.

## Common mistakes

- **No hypercare**, leaving users alone on day one.
- **Handover by email** with no runbooks or support model.
- **Projects that never formally close**, with the team still answering questions months later.
- **Benefits never measured.**
- **Lessons learned documents nobody reads.**

## Try it

List five go/no-go criteria for launching a new online ordering system across 40 stores.

Possible answer: (1) UAT passed with no open critical or high defects; (2) payment provider live and test transactions reconciled; (3) product and price data migrated and spot-checked in every store; (4) store staff trained and support rota for hypercare staffed; (5) rollback plan rehearsed and monitoring and alerts in place.

## Summary

- Prepare go-live with go/no-go criteria, a cutover plan and hypercare.
- Hand over to operations with documentation, access, support model, training and open items, and get formal acceptance.
- Close formally: acceptance, contracts, team release, archive, closure report, a benefits measurement plan and lessons learned that future projects will use.

## Key terms

- **Go/no-go decision:** The formal decision to launch.
- **Cutover:** The switch from old to new systems.
- **Hypercare:** A period of extra support after go-live.
- **Runbook:** Step-by-step operational instructions.
- **Closure report:** A final report comparing plans with results.
- **Benefits realisation:** Measuring the business benefits after delivery.
