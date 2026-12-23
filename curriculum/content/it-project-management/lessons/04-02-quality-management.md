---
title: Quality management
module: 4
position: 2
minutes: 30
objectives:
  - Define quality criteria and acceptance
  - Plan testing and reviews
  - Use quality metrics
skills: [project-control-risk]
sources:
  - title: "ISO/IEC 25010: software product quality model"
    url: https://iso25000.com/index.php/en/iso-25000-standards/iso-25010
  - title: "ISTQB glossary"
    url: https://glossary.istqb.org/
---

## Why this matters

Delivering on time and budget is worthless if the system crashes, loses orders or nobody can use it. Quality isn't added at the end by testers: it's planned from the start through clear criteria, reviews, testing and measurement. Poor quality also costs more the later it's found: a requirement misunderstood during design costs a conversation; the same mistake found in production costs an incident, rework and lost trust.

## What quality means

Quality is **fitness for purpose**: meeting requirements and the users' real needs. For software, **ISO/IEC 25010** lists characteristics such as functional suitability, performance efficiency, compatibility, usability (interaction capability), reliability, security, maintainability, portability and safety. A project chooses which matter most and how to measure them:

| Characteristic | Acceptance criterion example |
|---|---|
| Functional | All "must" user stories pass acceptance tests |
| Performance | 95% of checkout requests under 800 ms at 200 concurrent users |
| Reliability | 99.5% availability during the pilot month |
| Security | No high or critical findings in the penetration test |
| Usability | 8 of 10 test users complete an order without help |

## Quality assurance and quality control

- **Quality assurance (QA)**: preventing defects through process: standards, code reviews, definitions of done, training, CI pipelines.
- **Quality control (QC)**: finding defects in deliverables: testing, inspections, acceptance tests.

Both are planned in a **quality plan** or test strategy: what will be tested, how (unit, integration, system, performance, security, user acceptance), by whom, in which environments, with which entry and exit criteria.

## Testing levels in IT projects

- **Unit and integration tests** by developers, automated in CI.
- **System testing** of the complete solution against requirements.
- **Non-functional testing**: performance, security, accessibility, disaster recovery.
- **User acceptance testing (UAT)**: real users confirm it supports their work; often the formal gate for sign-off and payment to vendors.

(The **Software Testing Fundamentals** course covers techniques in depth.)

## Quality metrics

```python
weeks = [  # (week, defects found, defects closed, open critical)
    (1, 12, 4, 1), (2, 25, 15, 3), (3, 30, 28, 4), (4, 22, 30, 2), (5, 14, 24, 1), (6, 6, 7, 0),
]
open_total = 0
print("week  found  closed  open  critical")
for w, found, closed, crit in weeks:
    open_total += found - closed
    print(f"{w:4} {found:6} {closed:7} {open_total:5} {crit:9}")
exit_ok = open_total <= 5 and weeks[-1][3] == 0 and weeks[-1][1] < weeks[-2][1]
print(f"UAT exit criteria (≤5 open, 0 critical, falling find rate): {'met' if exit_ok else 'not met'}")
```

```text
week  found  closed  open  critical
   1     12       4     8         1
   2     25      15    18         3
   3     30      28    20         4
   4     22      30    12         2
   5     14      24     2         1
   6      6       7     1         0
UAT exit criteria (≤5 open, 0 critical, falling find rate): met
```

A **falling find rate**, few open defects and no critical ones suggest the system is stabilising; a find rate still rising near go-live is a warning that testing started too late or quality is poor. Other useful measures: defect leakage (found in production versus before), test coverage of requirements, and the share of builds passing automated tests.

## Common mistakes

- **Testing squeezed at the end** when the schedule slips.
- **No measurable acceptance criteria**, so "done" is argued.
- **Users seeing the system only at UAT.**
- **Ignoring non-functional quality** until production.
- **Cutting quality to hit a date** without telling the sponsor.

## Try it

Write two measurable acceptance criteria for an internal HR portal's leave-request feature, one functional and one non-functional.

Possible answer: functional: "An employee can submit a leave request, and their manager receives a notification and can approve or reject it; tested with 10 scenarios including overlapping requests." Non-functional: "The leave request page loads in under 2 seconds for 95% of requests with 300 concurrent users, and meets WCAG 2.1 AA accessibility checks."

## Summary

- Quality is fitness for purpose; choose the characteristics that matter and write measurable acceptance criteria.
- QA prevents defects through process; QC finds them through testing and inspection; plan both early.
- Track defect trends and exit criteria, and never trade quality for dates silently.

## Key terms

- **Quality:** Fitness for purpose and conformance to requirements.
- **Quality assurance:** Process activities that prevent defects.
- **Quality control:** Activities that detect defects.
- **Acceptance criteria:** Conditions a deliverable must meet to be accepted.
- **UAT:** User acceptance testing.
- **Exit criteria:** Conditions for ending a test phase.
