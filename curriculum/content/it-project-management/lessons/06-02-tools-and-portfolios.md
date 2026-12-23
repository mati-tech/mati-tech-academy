---
title: Tools and portfolios
module: 6
position: 2
minutes: 30
objectives:
  - Use project management tools
  - Prioritise projects in a portfolio
  - Choose metrics for project success
skills: [project-planning-scheduling, project-control-risk]
sources:
  - title: "Jira documentation"
    url: https://support.atlassian.com/jira-software-cloud/
  - title: "PMI: Standard for Portfolio Management"
    url: https://www.pmi.org/standards/portfolio-management
  - title: "Wikipedia: Weighted shortest job first (SAFe)"
    url: https://en.wikipedia.org/wiki/Scaled_agile_framework
---

## Why this matters

Tools make plans visible and shareable; the wrong tool, or a tool used badly, buries the team in admin. And beyond single projects, organisations must choose **which** projects to do at all: there's always more demand than capacity. Portfolio thinking helps put limited people and money where they create most value.

## Project tools

| Need | Examples |
|---|---|
| Task and backlog tracking | Jira, YouTrack, Azure DevOps, GitLab issues, Yandex Tracker, Trello, Kaiten |
| Scheduling and Gantt charts | MS Project, ProjectLibre, GanttProject, Smartsheet, Jira timeline |
| Documentation and knowledge | Confluence, Notion, wikis, shared drives |
| Communication | Teams, Slack, Telegram, email |
| Reporting | Dashboards in the tracker, Power BI, spreadsheets |

Choose tools the organisation already supports, keep **one source of truth** for tasks and status, automate reporting from the tool's data, and configure only as much process as you need.

## Portfolio prioritisation

A **portfolio** is all the projects competing for the same budget and people. Portfolio management selects, prioritises and balances them against strategy.

Common methods:

- **Scoring models**: weight criteria such as strategic fit, value, cost, risk and urgency.
- **Financial measures**: NPV, payback, return on investment.
- **WSJF** (weighted shortest job first, from SAFe): cost of delay ÷ job size, which favours valuable, urgent and small work.
- **Capacity limits**: start fewer projects and finish them faster; too many parallel projects slow everything down.

```python
projects = {   # cost of delay components (1-10) and job size (1-10)
    "Online ordering":          {"value": 9, "urgency": 8, "risk_reduction": 3, "size": 8},
    "Security: MFA rollout":    {"value": 5, "urgency": 7, "risk_reduction": 10, "size": 3},
    "New HR portal":            {"value": 6, "urgency": 3, "risk_reduction": 2, "size": 5},
    "Data warehouse":           {"value": 8, "urgency": 4, "risk_reduction": 4, "size": 10},
    "Replace old file servers": {"value": 3, "urgency": 6, "risk_reduction": 7, "size": 4},
}
ranked = sorted(projects.items(), key=lambda kv: (kv[1]["value"] + kv[1]["urgency"] + kv[1]["risk_reduction"]) / kv[1]["size"], reverse=True)
capacity, used = 15, 0
for name, p in ranked:
    cod = p["value"] + p["urgency"] + p["risk_reduction"]
    fits = used + p["size"] <= capacity
    used += p["size"] if fits else 0
    print(f"{name:26} cost of delay {cod:2} / size {p['size']:2} = WSJF {cod / p['size']:.1f}  -> {'start now' if fits else 'queue'}")
```

```text
Security: MFA rollout      cost of delay 22 / size  3 = WSJF 7.3  -> start now
Replace old file servers   cost of delay 16 / size  4 = WSJF 4.0  -> start now
Online ordering            cost of delay 20 / size  8 = WSJF 2.5  -> start now
New HR portal              cost of delay 11 / size  5 = WSJF 2.2  -> queue
Data warehouse             cost of delay 16 / size 10 = WSJF 1.6  -> queue
```

The small, urgent MFA rollout comes first even though online ordering is the most valuable, because it delivers a lot quickly. With limited capacity (15 size points), the HR portal and the large data warehouse wait. These scores support discussion; they don't replace it.

## Measuring project success

Delivering "on time, on budget, on scope" is **output** success. What really matters is **outcome** success: did the project deliver the benefits in the business case (fewer errors, more sales, lower costs) and did users adopt it? Track both, and tie projects to measurable outcomes from the start.

## Common mistakes

- **Too many tools**, with status scattered across them.
- **Starting every requested project at once.**
- **Prioritising by who shouts loudest.**
- **Judging success only by time and budget.**
- **Heavy tool configuration** that the team works around.

## Try it

Your team can run two projects at a time. Five are requested. What would you need to know to prioritise them, and how would you present the choice?

Possible answer: for each project: business value and strategic fit, urgency (cost of delay, deadlines, regulation), risk reduction, size and dependencies. Present a ranked list with scores and assumptions, show what starts now and what waits, and let leadership confirm the order, ideally reviewing it every quarter.

## Summary

- Use a small set of supported tools with one source of truth and automated reporting.
- Prioritise portfolios with scoring, financial measures or WSJF within capacity limits; start less, finish more.
- Measure success by outcomes and benefits, not only time, budget and scope.

## Key terms

- **Portfolio management:** Selecting and prioritising projects against strategy and capacity.
- **WSJF:** Weighted shortest job first, cost of delay ÷ job size.
- **Cost of delay:** The value lost by delaying work.
- **Output vs outcome:** What was delivered vs the benefit it produced.
- **Single source of truth:** One authoritative place for project data.
