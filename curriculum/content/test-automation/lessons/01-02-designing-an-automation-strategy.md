---
title: Designing an automation strategy
module: 1
position: 2
minutes: 35
objectives:
  - Decide what to automate
  - Prioritise by risk and value
  - Set goals and measures
skills: [test-automation-frameworks]
sources:
  - title: "ISTQB Certified Tester Advanced Level, Test Automation Engineering syllabus"
    url: https://www.istqb.org/certifications/certified-tester-test-automation-engineering-ctal-tae-v2-0/
  - title: "Lisa Crispin and Janet Gregory: Agile Testing quadrants"
    url: https://agiletester.ca/
  - title: "DORA: Capabilities, test automation"
    url: https://dora.dev/capabilities/test-automation/
---

## Why this matters

Without a strategy, automation grows by accident: whoever has time automates whatever they're looking at, usually through the UI, and after a year the team has a slow, fragile suite that misses the bugs that matter. A strategy decides **what** to automate, **at which level**, **when** tests run and **how success is measured**, based on risk and value. It's a short document the whole team agrees on, not a 50-page plan.

## What to automate

Good candidates:

- Checks run **often** (every commit, every release).
- **High-risk** behaviour: money, security, data loss, legal obligations, core user journeys.
- **Stable** requirements (automating features still changing daily wastes effort).
- Tedious, error-prone manual checks (many combinations, large data).
- Things humans can't check well (thousands of API cases, performance, every browser).

Poor candidates: one-off checks, usability and visual appeal judgements, rapidly changing prototypes, and tests whose automation costs more than the risk they cover.

## Risk-based prioritisation

Score each feature or scenario by **likelihood** of failure (complexity, change frequency, past bugs) and **impact** if it fails (users affected, money, safety), then choose the level and timing:

```python
features = [  # name, likelihood 1-5, impact 1-5, changes per month, can be tested below the UI?
    ("checkout payment", 4, 5, 6, True), ("price calculation with discounts", 5, 5, 10, True),
    ("login and password reset", 3, 5, 2, True), ("product search filters", 4, 3, 8, True),
    ("order history page layout", 2, 2, 3, False), ("newsletter signup", 2, 1, 1, True),
    ("admin CSV export", 3, 3, 1, True), ("homepage banner carousel", 2, 1, 4, False),
]
def plan(name, likelihood, impact, changes, below_ui):
    risk = likelihood * impact
    if risk >= 15: level = "unit + API on every commit, 1 end-to-end journey" if below_ui else "end-to-end on every commit"
    elif risk >= 8: level = "unit/API on every commit" if below_ui else "end-to-end nightly"
    else: level = "exploratory / manual spot checks"
    return risk, level
for f in sorted(features, key=lambda f: -f[1] * f[2]):
    risk, level = plan(*f)
    print(f"{f[0]:34} risk {risk:2d}  changes/month {f[3]:2d}  -> {level}")
manual_hours, runs_per_month = 6.0, 40                                   # regression pass by hand, runs needed
build_hours, maintain_per_month = 80.0, 6.0                              # to automate it, and keep it working
for month in (1, 3, 6, 12):
    saved = month * runs_per_month * manual_hours; spent = build_hours + month * maintain_per_month
    print(f"after {month:2d} months: manual effort avoided {saved:5.0f} h, automation cost {spent:4.0f} h -> {'pays off' if saved > spent else 'not yet'}")
```

```text
price calculation with discounts   risk 25  changes/month 10  -> unit + API on every commit, 1 end-to-end journey
checkout payment                   risk 20  changes/month  6  -> unit + API on every commit, 1 end-to-end journey
login and password reset           risk 15  changes/month  2  -> unit + API on every commit, 1 end-to-end journey
product search filters             risk 12  changes/month  8  -> unit/API on every commit
admin CSV export                   risk  9  changes/month  1  -> unit/API on every commit
order history page layout          risk  4  changes/month  3  -> exploratory / manual spot checks
newsletter signup                  risk  2  changes/month  1  -> exploratory / manual spot checks
homepage banner carousel           risk  2  changes/month  4  -> exploratory / manual spot checks
after  1 months: manual effort avoided   240 h, automation cost   86 h -> pays off
after  3 months: manual effort avoided   720 h, automation cost   98 h -> pays off
after  6 months: manual effort avoided  1440 h, automation cost  116 h -> pays off
after 12 months: manual effort avoided  2880 h, automation cost  152 h -> pays off
```

Pricing, payment and login get the most automation, mostly below the UI with one end-to-end journey; low-risk, rarely changing features stay with exploratory checks. The rough return-on-investment check shows automation of a frequently run regression pass pays for itself within the first month here, because it runs 40 times a month; the same suite run once a quarter might never pay off. Make these numbers explicit when arguing for (or against) automation work.

## Goals and measures

A strategy also sets goals the team can track:

- **Feedback time**: commit-stage tests under 10 minutes; full regression under 30.
- **Reliability**: flaky failure rate under 1% of runs.
- **Coverage of risk**: every high-risk scenario has an automated check (not "80% line coverage" as a target in itself).
- **Escaped defects**: production bugs that tests should have caught, reviewed in retrospectives.

## Common mistakes

- **Automating whatever is easiest** rather than what's risky.
- **Line coverage targets** that encourage meaningless tests.
- **No owner** for the suite's health.
- **Ignoring maintenance cost** in plans.
- **One-off strategy documents** never revisited.

## Try it

Your team is building a new online banking feature, "scheduled transfers", due in eight weeks. Outline the automation strategy in five bullet points.

Possible answer: (1) high risk (money moves on a schedule): automate the scheduling and execution logic thoroughly with unit tests (dates, time zones, month ends, holidays, insufficient funds); (2) API tests for create, edit, cancel and authorisation (users can't schedule from others' accounts); (3) one or two end-to-end journeys (create a transfer, see it executed) in a test environment with a controllable clock; (4) run unit and API tests on every commit, end-to-end on merge; (5) exploratory sessions on edge cases and usability, and monitoring of scheduled-job failures in production.

## Summary

- Automate frequent, high-risk, stable checks; leave one-off, judgement-based and rapidly changing ones to humans.
- Prioritise by likelihood × impact and choose the lowest test level that can catch the bug.
- Make return on investment and goals explicit: feedback time, reliability, risk coverage and escaped defects.

## Key terms

- **Automation strategy:** An agreed plan for what, where and when to automate.
- **Risk-based testing:** Prioritising tests by likelihood and impact of failure.
- **Return on investment (ROI):** Benefit compared with cost.
- **Escaped defect:** A bug found in production that testing should have caught.
- **Feedback time:** How long until a developer learns a change broke something.
