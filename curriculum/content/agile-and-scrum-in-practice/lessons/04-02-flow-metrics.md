---
title: Flow metrics
module: 4
position: 2
minutes: 30
objectives:
  - Measure cycle time, throughput and WIP
  - Apply Little's Law
  - Read cumulative flow diagrams and ageing work
skills: [kanban-flow-management, agile-planning-forecasting]
sources:
  - title: "Daniel Vacanti: Actionable Agile Metrics for Predictability"
    url: https://actionableagile.com/books/aamfp/
  - title: "John Little (1961): A Proof for the Queuing Formula L = λW"
    url: https://pubsonline.informs.org/doi/10.1287/opre.9.3.383
  - title: "The Kanban Guide: Flow metrics"
    url: https://kanbanguides.org/english/
---

## Why this matters

"We feel slow" isn't actionable; "half our items take more than 12 days and most of that time is waiting for review" is. Four simple flow metrics, measured from your board, show how work really moves, support forecasts and tell you whether improvements helped.

## The four flow metrics

| Metric | Definition | Answers |
| --- | --- | --- |
| **WIP** | Items started but not finished | How much are we juggling? |
| **Throughput** | Items finished per period | How much do we deliver? |
| **Cycle time** | Time from start to finish of one item | How long does an item take? |
| **Work item age** | Time since an in-progress item started | Which current items are getting stuck? |

Most tools (Jira, YouTrack, GitHub Projects with exports, Azure DevOps) record when items change state, so you can compute these.

## Little's Law

For a stable system, on average:

> **Average cycle time = Average WIP ÷ Average throughput**

If a team has 12 items in progress and finishes 4 per week, items take about 3 weeks. Halve WIP with the same throughput and cycle time halves. This is why WIP limits work.

## Computing metrics from board data

```python
from datetime import date
from statistics import mean, quantiles

items = [  # id, started, finished (None = still in progress)
    ("A", date(2026, 11, 2), date(2026, 11, 5)),  ("B", date(2026, 11, 3), date(2026, 11, 12)),
    ("C", date(2026, 11, 4), date(2026, 11, 7)),  ("D", date(2026, 11, 6), date(2026, 11, 20)),
    ("E", date(2026, 11, 9), date(2026, 11, 13)), ("F", date(2026, 11, 10), date(2026, 11, 14)),
    ("G", date(2026, 11, 11), date(2026, 11, 26)), ("H", date(2026, 11, 16), date(2026, 11, 19)),
    ("I", date(2026, 11, 17), None),              ("J", date(2026, 11, 23), None),
    ("K", date(2026, 11, 24), date(2026, 11, 27)), ("L", date(2026, 11, 25), None),
]
today = date(2026, 11, 30)
done = [(i, s, f) for i, s, f in items if f]
cycle = sorted((f - s).days + 1 for _, s, f in done)            # count both start and end day
p = quantiles(cycle, n=100, method="inclusive")
print(f"finished: {len(done)} items in 4 weeks -> throughput {len(done) / 4:.1f} per week")
print(f"cycle time: median {p[49]:.0f} days, 85th percentile {p[84]:.0f} days, max {cycle[-1]} days")
print("in progress (age in days):", {i: (today - s).days + 1 for i, s, f in items if not f})

wip_by_day = [sum(1 for _, s, f in items if s <= date(2026, 11, d) and (f is None or f >= date(2026, 11, d)))
              for d in range(2, 31)]
avg_wip, per_day = mean(wip_by_day), len(done) / 29
print(f"average WIP {avg_wip:.1f}; Little's Law cycle time ≈ {avg_wip / per_day:.1f} days "
      f"(measured mean {mean(cycle):.1f})")
```

```text
finished: 9 items in 4 weeks -> throughput 2.2 per week
cycle time: median 5 days, 85th percentile 14 days, max 16 days
in progress (age in days): {'I': 14, 'J': 8, 'L': 6}
average WIP 3.3; Little's Law cycle time ≈ 10.6 days (measured mean 7.4)
```

The Little's Law estimate (10.6 days) is higher than the measured mean (7.4) because the law assumes a stable system: in this short window three unfinished items still count as WIP, and arrivals didn't match departures. Over longer, stable periods the two converge, so use the law to reason about WIP, not as an exact calculator.

Use **percentiles**, not averages, for service expectations: "85% of items finish within N days" is a commitment you can keep. Item I has been in progress for 14 days, already at the 85th percentile: that's the one to discuss at the next Daily Scrum.

## Visual tools

- **Cycle time scatterplot**: one dot per finished item (finish date vs cycle time) with percentile lines; outliers stand out.
- **Throughput run chart**: items finished per week.
- **Cumulative flow diagram (CFD)**: stacked bands for each state over time. Widening bands mean growing queues (a bottleneck); parallel bands mean stable flow; flat "Done" means nothing is finishing.
- **Ageing work chart**: current items by state and age, compared with percentile lines.

## Using metrics well

- Discuss them in retrospectives and reviews; look for causes (waiting, blocked, large items).
- Improve one thing at a time (lower WIP, smaller items, faster reviews) and watch the effect.
- Don't use flow metrics to judge individuals.

## Common mistakes

- **Averages instead of percentiles.**
- **Measuring from "created"** instead of "started" when you mean cycle time.
- **Ignoring ageing items** until they're very late.
- **Comparing teams** with different work by raw numbers.

## Try it

A team has an average WIP of 20 items and finishes 5 items per week. Using Little's Law, what's the average cycle time, and what happens if they limit WIP to 10 with the same throughput?

Possible answer: 20 ÷ 5 = 4 weeks on average; with WIP 10 it becomes about 2 weeks. In practice throughput often rises too, because less multitasking and fewer blockages mean work finishes faster.

## Summary

- Track WIP, throughput, cycle time and work item age from board data.
- Little's Law links them: cycle time = WIP ÷ throughput; less WIP means faster delivery.
- Use percentiles, scatterplots, CFDs and ageing charts to spot problems and set expectations.

## Key terms

- **Cycle time:** Time from starting to finishing an item.
- **Throughput:** Items finished per period.
- **Little's Law:** WIP = throughput × cycle time.
- **Cumulative flow diagram:** Stacked chart of items in each state over time.
- **Work item age:** Time an unfinished item has been in progress.
