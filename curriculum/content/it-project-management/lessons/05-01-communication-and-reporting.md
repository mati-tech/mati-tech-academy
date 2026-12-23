---
title: Communication and reporting
module: 5
position: 1
minutes: 30
objectives:
  - Plan stakeholder communication
  - Write status reports
  - Run effective meetings
skills: [project-stakeholder-leadership]
sources:
  - title: "PMI: The essential role of communications (Pulse of the Profession)"
    url: https://www.pmi.org/learning/thought-leadership/pulse/the-essential-role-of-communications
  - title: "Atlassian: Project status report template"
    url: https://www.atlassian.com/software/confluence/templates/project-status
---

## Why this matters

Project managers spend most of their time communicating. Sponsors who are surprised by bad news lose trust; teams who don't know priorities waste effort; users who aren't told about changes resist them. A deliberate communication plan and honest, concise reports prevent most of these problems.

## The communication plan

For each stakeholder group (from the stakeholder register), decide **what** they need, **how often**, **in which format** and **from whom**:

| Audience | What | Frequency | Channel | Owner |
|---|---|---|---|---|
| Sponsor and steering committee | Status, decisions needed, risks, budget | Every 2 weeks | Steering meeting + one-page report | PM |
| Project team | Priorities, blockers, changes | Daily / weekly | Stand-up, tracker, team chat | PM / Scrum Master |
| Store managers | Rollout dates, training, what changes for them | Monthly, then weekly before go-live | Email newsletter, short demo | Change lead |
| IT operations and support | Handover, runbooks, go-live plan | From month 3 | Workshops, documentation | Tech lead |
| Vendors | Plans, issues, acceptance | Weekly | Joint status call | PM |

## Status reports

A good status report fits on one page and answers: **where are we, what's the risk, what do you need to decide?**

```text
Online ordering – status 14 March                         Overall: AMBER
Schedule: AMBER  Pilot slips from 5 to 15 May: payment provider API delay (4 weeks).
Budget:   GREEN  Spent 3.9 M of 9.0 M; forecast 9.3 M (within contingency).
Scope:    GREEN  No changes this period; CR-07 (SBP payments) awaiting decision.
Quality:  GREEN  UAT plan approved; automated test pass rate 97%.

Done since last report: catalogue pages complete; store dashboard demo to 5 managers.
Next two weeks: start payment integration with sandbox; data migration dry run.
Top risks: payment API (high, mitigation: weekly vendor call); key DBA overallocated (medium).
Decisions needed: approve CR-07 or defer to release 2 (by 21 March).
```

**RAG status** (red, amber, green) should follow agreed definitions, for example: green = on track within tolerances; amber = at risk, recovery plan in place; red = tolerance will be exceeded, sponsor action needed. Report bad news **early**, with a plan: a manageable amber in March is better than a surprise red in May.

## Meetings that work

- Every meeting has a **purpose**, an **agenda**, the **right people** (not everyone) and a **time limit**.
- Send materials in advance; start with decisions needed.
- End with **actions**: what, who, by when, and send short minutes the same day.
- Replace status meetings with written updates where possible; use meetings for decisions and problem-solving.

Typical project meetings: kick-off, steering committee, team stand-ups and planning, risk reviews, demos, retrospectives, go/no-go before launch.

## Writing for busy readers

Lead with the conclusion and the decision needed. Use plain language, specific numbers and dates, and short paragraphs. Avoid jargon with non-technical audiences: "users can pay with SBP" rather than "integrated the Faster Payments System API". (The **Communication and Teamwork for Engineers** course covers this in depth.)

## Common mistakes

- **Watermelon reporting**: green outside, red inside.
- **Reports full of activity** but no decisions or risks.
- **One message for every audience.**
- **Meetings without agendas or actions.**
- **Delivering bad news late** or only in writing.

## Try it

Write the "decisions needed" and "top risks" lines for a project where a vendor has announced a 3-week delay to a key component.

Possible answer: "Decisions needed (by Friday): choose between (a) moving go-live by 3 weeks, (b) launching on time without the reporting module, or (c) paying the vendor 400 000 RUB for extra staff to recover 2 of the 3 weeks." "Top risk: further vendor slippage (high); mitigation: weekly milestone checks and penalty clause review with legal."

## Summary

- Plan communication per audience: what, how often, which channel and from whom.
- Status reports are one page with RAG ratings against agreed definitions, progress, risks and decisions needed; deliver bad news early with a plan.
- Run purposeful meetings that end with owned actions, and write for busy readers.

## Key terms

- **Communication plan:** Who gets what information, when and how.
- **Status report:** A periodic summary of project health.
- **RAG status:** Red, amber, green health indicators.
- **Steering committee:** Senior stakeholders who guide and decide.
- **Watermelon reporting:** Reports that look green while the project is red.
