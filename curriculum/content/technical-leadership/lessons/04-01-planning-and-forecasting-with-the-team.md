---
title: Planning and forecasting with the team
module: 4
position: 1
minutes: 35
objectives:
  - Break work into deliverable slices
  - Forecast with throughput data
  - Communicate uncertainty
skills: [engineering-delivery-leadership]
sources:
  - title: "Daniel Vacanti: When Will It Be Done? (Actionable Agile)"
    url: https://actionableagile.com/books/wwibd/
  - title: "Mike Cohn: Agile Estimating and Planning"
    url: https://www.mountaingoatsoftware.com/books/agile-estimating-and-planning
  - title: "Wikipedia: Monte Carlo method"
    url: https://en.wikipedia.org/wiki/Monte_Carlo_method
---

## Why this matters

"When will it be done?" is the question technical leaders hear most, and a wrong answer damages trust in both directions: the business plans around a date the team never believed, and the team works under pressure for a commitment it didn't make. Good planning slices work so value arrives early, uses the team's own history to forecast, and communicates uncertainty honestly.

## Slicing work

- **Vertical slices**: each piece delivers something usable end to end (a thin version of the feature through UI, API and database), rather than horizontal layers ("all the database work first").
- **Walking skeleton**: the thinnest end-to-end version first, then thicken.
- **Small items**: work items of 1–3 days flow better and make forecasts reliable; split anything bigger.
- **Identify risky unknowns early** and do spikes on them first.
- **Milestones with value**: "customers can track orders" rather than "backend 60% done".

## Forecasting from throughput

Instead of estimating every item in story points, count how many items the team actually finishes per week (its **throughput**) and simulate many possible futures (Monte Carlo):

```python
import numpy as np

history = [4, 6, 3, 7, 5, 2, 6, 5, 4, 8, 5, 3]      # items finished per week over the last 12 weeks
backlog = 48                                        # items remaining for the release (after splitting)
rng = np.random.default_rng(7)

weeks_needed = []
for _ in range(20_000):
    done, weeks = 0, 0
    while done < backlog:
        done += rng.choice(history)                 # sample a past week at random
        weeks += 1
    weeks_needed.append(weeks)
weeks_needed = np.array(weeks_needed)
for p in (50, 85, 95):
    print(f"{p}% chance of finishing within {np.percentile(weeks_needed, p):.0f} weeks")

# How many items can we finish in the 8 weeks before the trade show?
done_in_8 = np.array([rng.choice(history, 8).sum() for _ in range(20_000)])
print(f"in 8 weeks: 85% confident of at least {np.percentile(done_in_8, 15):.0f} items, 50% of {np.percentile(done_in_8, 50):.0f}")
```

```text
50% chance of finishing within 10 weeks
85% chance of finishing within 12 weeks
95% chance of finishing within 12 weeks
in 8 weeks: 85% confident of at least 34 items, 50% of 39
```

Answer with a **range and a confidence**: "85% likely within 12 weeks; 50% within 10". For fixed dates, flip the question: "By the trade show we can be 85% confident of delivering the top 34 items; let's make sure the most important are at the top." Recalculate weekly as new data arrives, and remember that the backlog usually **grows** as you learn (add a growth allowance or track it).

## Communicating uncertainty

- Give **ranges, not single dates**, and say what would change them (scope growth, team changes, dependencies).
- Prefer **fixed time, flexible scope**: agree the date and order the scope by value.
- Share **progress visibly** (burn-up charts showing done work and total scope over time).
- Raise risks **early**: bad news shared in week 3 is a planning input; in week 11 it's a crisis.
- Avoid **commitment pressure** ("can you just say yes to March?"); explain the data and offer options.

## Common mistakes

- **Horizontal slicing** that delivers nothing usable until the end.
- **Single-date estimates** treated as promises.
- **Ignoring scope growth.**
- **Precise story-point arithmetic** on huge, unsplit items.
- **Hiding bad news** until the deadline.

## Try it

Your director wants a firm date for a feature set of 70 items; your team finishes 4–7 items per week. What do you say?

Possible answer: run a throughput forecast and present it as a range: for example "about 50% likely in 13 weeks, 85% in 15 weeks, assuming the scope doesn't grow; historically our scope grows 10–20% as we learn, which adds 1–3 weeks". Offer options: fix the date at 12 weeks and deliver the highest-value items first (about 55–60 items with high confidence), or reduce scope, or remove a dependency that slows us down. Commit to updating the forecast weekly and flagging changes immediately.

## Summary

- Slice work vertically into small, valuable items, with a walking skeleton and early spikes on unknowns.
- Forecast from the team's own throughput with Monte Carlo simulation; answer with ranges and confidence levels, and recalculate regularly.
- Communicate uncertainty with ranges, fixed time and flexible scope, visible progress and early risk warnings.

## Key terms

- **Vertical slice:** An end-to-end increment of usable functionality.
- **Walking skeleton:** The thinnest working end-to-end implementation.
- **Throughput:** Number of work items finished per period.
- **Monte Carlo forecast:** Forecasting by simulating many possible futures from historical data.
- **Burn-up chart:** A chart of completed work against total scope.
