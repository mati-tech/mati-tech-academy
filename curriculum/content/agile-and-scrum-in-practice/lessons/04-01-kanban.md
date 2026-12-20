---
title: Kanban
module: 4
position: 1
minutes: 30
objectives:
  - Visualise work on a Kanban board
  - Limit work in progress
  - Manage flow with explicit policies and classes of service
skills: [kanban-flow-management]
sources:
  - title: "The Kanban Guide"
    url: https://kanbanguides.org/
  - title: "David J. Anderson: Kanban: Successful Evolutionary Change for Your Technology Business"
    url: https://kanban.university/kanban-book/
  - title: "Scrum.org: The Kanban Guide for Scrum Teams"
    url: https://www.scrum.org/resources/kanban-guide-scrum-teams
---

## Why this matters

Many teams are busy all day yet finish little: everyone has five things "in progress", work waits between people, and urgent requests interrupt everything. **Kanban** makes the flow of work visible and limits how much is started at once, so work finishes faster and more predictably. It works with or without Scrum.

## Core practices

The Kanban Guide (2020) describes three practices:

1. **Define and visualise the workflow** on a board.
2. **Actively manage items in the workflow**: control work in progress (WIP), avoid items ageing, unblock work.
3. **Improve the workflow** using data and feedback.

Kanban starts **with what you do now** and evolves it gradually, rather than imposing new roles.

## The board

```text
| Backlog | Ready (5) | In progress (3) | Review (2) | Testing (2) | Done |
|---------|-----------|-----------------|------------|-------------|------|
| ...     | [#41]     | [#37] [#38]     | [#35]      | [#33]       | ...  |
|         | [#42]     | [#39 BLOCKED]   |            |             |      |
```

- **Columns** reflect real workflow states, including waiting states ("Ready for review") where work typically queues.
- Numbers in brackets are **WIP limits**: the maximum items allowed in that column.
- **Cards** show item, owner, type and **age** (days since started); blocked cards are marked.
- **Swimlanes** can separate work types or classes of service.

## WIP limits

When a column is full, nobody starts new work there; instead the team helps finish what's in progress ("**stop starting, start finishing**"). Limiting WIP:

- Reduces multitasking and context switching.
- Exposes bottlenecks (review is always full → more reviewers or smaller changes).
- Shortens cycle times (next lesson, Little's Law).

Start with a limit a bit lower than current WIP, observe, and adjust in retrospectives.

## Pull, not push

Work is **pulled** into a column when there's capacity, not pushed by managers. Work from the right of the board first: finishing and unblocking beats starting.

## Explicit policies

Write down the rules: what "Ready" means, WIP limits, when an item can move to Done (Definition of Done), how blocked items are handled, how urgent work enters. Visible policies end endless debates.

## Classes of service

Different work has different urgency:

| Class | Example | Policy |
| --- | --- | --- |
| **Expedite** | Payment outage | Pull immediately, may exceed WIP (max 1 at a time) |
| **Fixed date** | Legal change effective 1 January | Start early enough to meet the date |
| **Standard** | Normal features | First in, first out by priority |
| **Intangible** | Refactoring, upgrades | Keep a share of capacity (for example 15%) |

## Kanban and Scrum together

Scrum teams can use Kanban practices inside sprints: WIP limits, flow metrics in Sprint Planning and Reviews, and pull. Pure Kanban teams often add **cadences**: regular replenishment (choose what's next), delivery planning, and service delivery reviews.

## Common mistakes

- **A board without WIP limits** (just a to-do list).
- **Hidden queues** with no "waiting" columns.
- **Ignoring blocked and ageing cards.**
- **Everything marked expedite.**

## Try it

A support team has 25 tickets "in progress" for 5 people, with many waiting for other departments. Design a Kanban board and policies to improve flow.

Possible answer: columns: New → Triage (limit 5) → In progress (limit 6) → Waiting on others (limit 6, with the date requested) → Verify with customer (limit 4) → Done. Policies: expedite lane for outages (max 1), pull from the right first, daily review of blocked and ageing items over 5 days, escalation of items waiting more than 3 days on another department, and a monthly review of flow metrics.

## Summary

- Kanban visualises workflow, actively manages items and improves continuously, starting from current practice.
- WIP limits and pull reduce multitasking, expose bottlenecks and shorten cycle times.
- Explicit policies and classes of service handle different kinds of work fairly; Kanban combines well with Scrum.

## Key terms

- **Kanban board:** A visual representation of workflow states and items.
- **WIP limit:** Maximum items allowed in a state.
- **Pull system:** Starting work only when there's capacity.
- **Class of service:** A policy for handling a type of work.
- **Bottleneck:** The stage that limits overall flow.
