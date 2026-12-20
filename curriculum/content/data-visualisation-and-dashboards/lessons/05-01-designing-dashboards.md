---
title: Designing dashboards
module: 5
position: 1
minutes: 30
objectives:
  - Define the audience, decisions and KPIs
  - Lay out a dashboard with a clear hierarchy
  - Choose between operational, analytical and strategic dashboards
skills: [dashboard-development, data-visualisation-design]
sources:
  - title: "Stephen Few: Information Dashboard Design"
    url: https://www.perceptualedge.com/library.php
  - title: "Microsoft: Tips for designing a great Power BI dashboard"
    url: https://learn.microsoft.com/en-us/power-bi/create-reports/service-dashboards-design-tips
  - title: "Google: Looker Studio help"
    url: https://support.google.com/looker-studio/
---

## Why this matters

A dashboard is a screen people return to again and again to monitor something and decide what to do. Most dashboards fail not because of bad charts but because nobody defined who uses them and for which decisions: they become walls of numbers nobody looks at. Design starts with people, not widgets.

## Start with users and decisions

Interview the intended users and write down:

| Question | Example (online shop operations manager) |
| --- | --- |
| Who uses it, how often, on what device? | Operations manager, every morning, laptop; the CEO weekly on a phone |
| Which decisions does it support? | Add couriers? Restock? Contact unhappy customers? |
| Which questions must it answer in 10 seconds? | Are today's orders on track? Is anything late or out of stock? |
| What counts as good or bad? | Targets, thresholds, comparison periods |
| What action follows? | Links to the order list, the supplier contact |

## Kinds of dashboard

| Type | Audience | Refresh | Content |
| --- | --- | --- | --- |
| **Operational** | Staff running a process | Real-time to hourly | Current status, alerts, queues |
| **Analytical** | Analysts, managers | Daily | Trends, breakdowns, filters, drill-down |
| **Strategic** | Executives | Weekly/monthly | Few KPIs against targets, long trends |

Don't mix all three on one screen.

## Choosing KPIs

A **KPI** (key performance indicator) is a measure tied to a goal. Good KPIs are few (about 3–7 per dashboard), clearly defined (exact formula, filters, time zone), actionable, and shown **with context**: target, previous period, trend.

```text
Orders today          Late deliveries        Customer rating
  1,284                  3.1%  ▲ 0.8 pt          4.6 / 5
  +6% vs last Monday     target < 2.5%           ▬ stable
```

## Layout and hierarchy

- **Top left first**: people scan in an F or Z pattern; put the most important KPIs at the top, details below.
- **Overview first, then zoom and filter, then details on demand** (Shneiderman's mantra): KPI tiles → trend charts → breakdowns → tables.
- **Group related items** in sections with clear headings; align to a grid; use whitespace.
- **Consistency**: same colours for the same meaning, same time ranges, same number formats.
- **Fit one screen** for operational and strategic dashboards; analytical dashboards can use tabs or pages.
- **Filters** at the top or side, with the active filters visible; sensible defaults (last 30 days).
- **Status colour** only for status (red = needs action), not decoration.
- **Mobile**: design a separate phone layout for people who check on phones.

## Before building

Sketch on paper or a whiteboard, show it to users, adjust, then build. A low-fidelity mock-up with fake numbers saves days of rework.

## Common mistakes

- **No defined audience or decisions.**
- **Too many KPIs** and charts on one page.
- **Numbers without context** (no target or comparison).
- **Decorative gauges and 3-D charts** that waste space.

## Try it

Sketch a one-screen dashboard for a café owner who checks it every evening on a phone.

Possible answer: top: today's revenue vs same weekday average, number of orders, average bill; middle: a line of revenue for the last 30 days with the 7-day average; bottom: top 5 items today as a sorted bar chart and a low-stock list with links to reorder; no more than one screen of scrolling, large readable numbers, red only for low stock.

## Summary

- Start from users, decisions and questions; define what good and bad look like.
- Choose the dashboard type (operational, analytical, strategic) and a few well-defined KPIs with context.
- Lay out overview first, then details; group, align, keep consistent, and sketch before building.

## Key terms

- **Dashboard:** A display of key information for monitoring and decisions.
- **KPI:** Key performance indicator tied to a goal.
- **Drill-down:** Going from a summary to more detail.
- **Visual hierarchy:** Arranging elements by importance.
- **Mock-up:** A quick sketch of a design.
