---
title: Estimation and forecasting
module: 3
position: 3
minutes: 30
objectives:
  - Estimate with story points and planning poker
  - Forecast with velocity ranges and Monte Carlo simulation
  - Explain the limits of estimates
skills: [agile-planning-forecasting]
sources:
  - title: "Mike Cohn: Agile Estimating and Planning"
    url: https://www.mountaingoatsoftware.com/books/agile-estimating-and-planning
  - title: "Daniel Vacanti: When Will It Be Done?"
    url: https://actionableagile.com/books/wwibd/
  - title: "Scrum.org: The Kanban Guide for Scrum Teams"
    url: https://www.scrum.org/resources/kanban-guide-scrum-teams
---

## Why this matters

"When will it be ready?" is the question every stakeholder asks. Agile teams can't promise exact dates for uncertain work, but they can give honest forecasts with ranges and probabilities, based on data. Estimation helps the team understand work; forecasting helps the organisation plan.

## Relative estimation with story points

People are bad at estimating absolute time and better at comparing: "this is about twice as big as that". **Story points** are relative units combining effort, complexity and uncertainty, often on a modified Fibonacci scale (1, 2, 3, 5, 8, 13, 20...). The gaps grow because uncertainty grows with size.

**Planning poker**: the Product Owner explains an item; everyone chooses a card privately; all reveal at once; the highest and lowest explain their reasoning; repeat until close. The discussion (discovering hidden work or misunderstandings) is often more valuable than the number.

Other techniques: **T-shirt sizes** (S, M, L, XL) for rough roadmap sizing, **affinity estimation** (sorting many items quickly), and **#NoEstimates** approaches that skip sizing and forecast from the count of items finished, if items are similar in size after splitting.

Story points are **for the team**, not for comparing teams or measuring individual performance.

## Velocity and its limits

**Velocity** is the amount of work (points or items) a team finishes per sprint. It varies: holidays, sick days, unexpected work. Use a **range** from recent history, not a single average, and never set velocity targets (teams inflate estimates to meet them: Goodhart's law).

## Monte Carlo forecasting

A **Monte Carlo simulation** uses the team's actual past throughput to simulate many possible futures and answers "how likely are we to finish by date X?" or "how many items by date X?":

```python
import random

random.seed(11)
past_sprints = [7, 12, 4, 9, 11, 5, 8, 10]         # items finished in each recent sprint
remaining = 60                                      # items left in the release

def sprints_needed():
    done, sprints = 0, 0
    while done < remaining:
        done += random.choice(past_sprints)         # sample a plausible sprint from history
        sprints += 1
    return sprints

runs = sorted(sprints_needed() for _ in range(10_000))
for confidence in (50, 85, 95):
    print(f"{confidence}% confident: done within {runs[int(len(runs) * confidence / 100) - 1]} sprints")
average = sum(past_sprints) / len(past_sprints)
print(f"naive average forecast: {remaining / average:.1f} sprints")
```

```text
50% confident: done within 8 sprints
85% confident: done within 9 sprints
95% confident: done within 9 sprints
naive average forecast: 7.3 sprints
```

Dividing by the average suggests just over 7 sprints, but in half of the simulated futures the team needs 8 or more, and to be 85% confident you should plan for 9. Communicate the forecast as "85% likely within N sprints", update it every sprint, and add a buffer for new scope (backlogs usually grow during a release). Tools like ActionableAgile and Jira plugins run these simulations on real board data.

## Fixed dates and scope

When a date is fixed (a trade fair, a legal deadline), forecast **how much** can be done by then, and order the backlog so the most important items finish first. When scope is fixed, forecast the date range. Fixing both scope and date with uncertain work means quality or people pay the price.

## Common mistakes

- **Converting points to hours** or comparing teams' velocity.
- **Single-number deadlines** for uncertain work.
- **Velocity targets**, which inflate estimates.
- **Long estimation meetings** for distant, uncertain items.

## Try it

A team's last six sprints finished 12, 15, 9, 14, 11 and 13 points; 75 points remain. Give a rough forecast with a range and explain how you'd communicate it.

Possible answer: average 12.3 points per sprint; between 9 and 15 per sprint the work takes about 5 to 8.3 sprints, so roughly 6 sprints is typical and 7–8 a safe estimate. Communicate: "Most likely in 6–7 sprints; we're 85% confident by sprint 8 if scope doesn't grow; we'll update the forecast after every sprint", ideally backed by a Monte Carlo run.

## Summary

- Story points estimate relative size; planning poker surfaces different understandings.
- Velocity varies: use ranges, don't set targets or compare teams.
- Monte Carlo simulation of past throughput gives probabilistic forecasts; fix scope or date, not both.

## Key terms

- **Story point:** A relative unit of size and uncertainty.
- **Planning poker:** Consensus estimation with private cards.
- **Velocity:** Work completed per sprint.
- **Throughput:** Items finished per period.
- **Monte Carlo simulation:** Repeated random sampling to estimate probabilities.
