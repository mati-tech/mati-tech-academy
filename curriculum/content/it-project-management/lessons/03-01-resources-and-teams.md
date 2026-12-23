---
title: Resources and teams
module: 3
position: 1
minutes: 30
objectives:
  - Plan roles with a RACI matrix
  - Level resources and avoid overallocation
  - Work with matrix organisations
skills: [project-planning-scheduling, project-stakeholder-leadership]
sources:
  - title: "Wikipedia: Responsibility assignment matrix (RACI)"
    url: https://en.wikipedia.org/wiki/Responsibility_assignment_matrix
  - title: "Wikipedia: Resource levelling"
    url: https://en.wikipedia.org/wiki/Resource_leveling
---

## Why this matters

A schedule assumes people are available to do the work. In reality, the one database specialist is on three projects, a key developer is on holiday in May, and nobody is sure who approves the test results. Planning **who** does **what**, and checking that nobody is booked at 150%, keeps schedules honest.

## Roles and RACI

A **RACI matrix** lists deliverables or decisions against people or roles:

- **R**esponsible: does the work (one or more).
- **A**ccountable: owns the outcome and signs off (exactly **one** per item).
- **C**onsulted: gives input before (two-way).
- **I**nformed: told about it after (one-way).

| Deliverable | Sponsor | PM | Tech lead | Developers | Security | Store managers |
|---|---|---|---|---|---|---|
| Charter | A | R | C | | | I |
| Architecture | I | C | A | R | C | |
| Payment integration | | I | A | R | C | |
| UAT sign-off | A | R | C | | | R |
| Go-live decision | A | R | C | I | C | I |

Check the matrix: every row needs exactly one A; rows with no R won't get done; a column full of A's is a bottleneck.

## Resource planning and levelling

From the schedule, list who is needed when. **Overallocation** happens when someone is assigned more work than their available hours in a period. Fix it by:

- **Levelling**: delaying non-critical tasks within their float so the person's load fits (may lengthen the project if critical tasks are involved).
- **Smoothing**: levelling only within float, keeping the end date.
- Reassigning work, adding people, or reducing scope.

```python
assignments = [   # (person, task, start week, end week, share of their time)
    ("Olga (DBA)", "Data migration", 3, 5, 0.6), ("Olga (DBA)", "Backend schema", 2, 4, 0.5),
    ("Olga (DBA)", "Other project: ERP upgrade", 1, 8, 0.3),
    ("Ivan (dev)", "Backend API", 2, 6, 1.0), ("Ivan (dev)", "Payment integration", 6, 7, 1.0),
    ("Anna (QA)", "Test plan", 3, 4, 0.5), ("Anna (QA)", "Testing", 7, 8, 1.0),
]
people = sorted({a[0] for a in assignments})
print("week:        " + " ".join(f"{w:>4}" for w in range(1, 9)))
for person in people:
    loads = [sum(share for p, _, s, e, share in assignments if p == person and s <= w <= e) for w in range(1, 9)]
    cells = " ".join(f"{round(l * 100):>3}%" if l else "   -" for l in loads)
    flags = [w for w, l in zip(range(1, 9), loads) if l > 1.0]
    print(f"{person:12} {cells}" + (f"   overallocated in weeks {flags}" if flags else ""))
```

```text
week:           1    2    3    4    5    6    7    8
Anna (QA)       -    -  50%  50%    -    - 100% 100%
Ivan (dev)      - 100% 100% 100% 100% 200% 100%    -   overallocated in weeks [6]
Olga (DBA)    30%  80% 140% 140%  90%  30%  30%  30%   overallocated in weeks [3, 4]
```

Olga is booked at 140% in weeks 3–4 because she also supports another project. Options: move data migration to start after the schema work (if it has float), ask the ERP project to release her for those weeks, or give part of the schema work to another developer. Ivan is double-booked in week 6, where his two full-time tasks overlap: another conflict to resolve.

## Matrix organisations

In most IT organisations, team members report to a **functional manager** (head of development, head of infrastructure) while working on projects led by a PM: a **matrix**. The PM has to **negotiate** for people's time, agree commitments with their managers, and make conflicts visible early. In a strong matrix the PM has more authority; in a weak one, mostly coordination. Being clear and reliable about what you need, and when, earns cooperation.

## Building the team

- Find the **skills** needed (from the WBS), not just headcount.
- Plan **onboarding**: access, environments, introductions.
- Agree **working agreements**: meeting times, response expectations, how decisions are made.
- Account for **holidays**, training and support duties: assume 60–80% availability for project work.

## Common mistakes

- **Several A's or none** in a RACI row.
- **Planning people at 100%** with no time for meetings, support or holidays.
- **Ignoring other projects** that share the same people.
- **Assuming everyone is interchangeable.**
- **Resolving conflicts silently** instead of escalating to managers or the sponsor.

## Try it

Two critical tasks in weeks 5–6 both need your only security engineer at 80%. What options do you have, and what would you escalate?

Possible answer: options: sequence them (one moves, which may delay the project because both are critical), split the work so part is done by another engineer with review, bring in a contractor, or reduce scope of one task. Escalate the trade-off to the sponsor or the security manager: either a short delay, extra cost, or borrowing someone from another team.

## Summary

- Use a RACI matrix with exactly one Accountable per item to make responsibilities clear.
- Build a resource view from the schedule, detect overallocation and level or reassign work.
- In matrix organisations, negotiate for people's time, plan realistic availability and escalate conflicts early.

## Key terms

- **RACI matrix:** Responsible, accountable, consulted, informed.
- **Overallocation:** Assigning someone more work than their available time.
- **Resource levelling:** Adjusting the schedule to resolve overallocation.
- **Matrix organisation:** Staff report to functional managers while working on projects.
- **Functional manager:** The line manager of a team member.
