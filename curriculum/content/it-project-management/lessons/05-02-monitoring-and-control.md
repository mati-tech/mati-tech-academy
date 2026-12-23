---
title: Monitoring and control
module: 5
position: 2
minutes: 30
objectives:
  - Track progress against the baseline
  - Use RAG status and dashboards honestly
  - Take corrective action
skills: [project-control-risk]
sources:
  - title: "Wikipedia: Burn down chart"
    url: https://en.wikipedia.org/wiki/Burn_down_chart
  - title: "Wikipedia: Project management triangle"
    url: https://en.wikipedia.org/wiki/Project_management_triangle
---

## Why this matters

Plans are guesses; reality diverges every week. Monitoring compares what's happening with the baseline, and control means acting on the difference while it's still small. Projects rarely fail suddenly: they slip a day at a time while nobody looks.

## What to monitor

| Area | Measures |
|---|---|
| Schedule | Milestones hit or missed, critical path slack, SPI, burn-up/burn-down |
| Cost | Actual vs planned, CPI, EAC, committed costs |
| Scope | Changes approved and pending, backlog growth |
| Quality | Defect trends, test pass rates, acceptance results |
| Risk | New risks, triggers firing, reserve used |
| Team | Overtime, availability, morale |
| Stakeholders | Engagement, satisfaction, open concerns |

## Burn-up charts

For incremental and agile delivery, a **burn-up chart** shows completed work against total scope over time. Projecting the trend forward shows when the work will finish, and scope growth is visible instead of hidden.

```python
weeks = list(range(1, 9))
done = [8, 17, 24, 33, 40, 46, 54, 61]                 # cumulative story points completed
scope = [120, 120, 125, 130, 130, 138, 140, 140]        # total scope (it grew)
recent = (done[-1] - done[-4]) / 3                       # average velocity over the last 3 weeks
remaining = scope[-1] - done[-1]
print(f"velocity (last 3 weeks): {recent:.1f} points/week; remaining {remaining} points")
print(f"forecast finish: week {weeks[-1] + remaining / recent:.0f} (planned: week 16)")
growth = scope[-1] - scope[0]
print(f"scope grew by {growth} points ({growth / scope[0]:.0%}) since the baseline")
for label, v in [("optimistic (best week)", max(b - a for a, b in zip(done, done[1:]))),
                 ("pessimistic (worst week)", min(b - a for a, b in zip(done, done[1:])))]:
    print(f"  {label}: week {weeks[-1] + remaining / v:.0f}")
```

```text
velocity (last 3 weeks): 7.0 points/week; remaining 79 points
forecast finish: week 19 (planned: week 16)
scope grew by 20 points (17%) since the baseline
  optimistic (best week): week 17
  pessimistic (worst week): week 21
```

The team will finish around week 19 (somewhere between weeks 17 and 21), not 16, largely because scope grew 17%. That's a fact to present to the sponsor with options, not a reason to push the team to work weekends.

## Corrective and preventive action

When monitoring shows a deviation:

1. **Understand the cause**: estimates wrong, unplanned work, a blocker, scope growth, a resource gap.
2. **Generate options**: re-sequence, add or reassign people, remove blockers, cut or defer scope, use reserves, change approach.
3. **Decide at the right level**: within the PM's tolerances, act; beyond them, escalate with options (management by exception).
4. **Update** plans and baselines through change control if targets change.

Corrective actions fix current deviations; **preventive actions** stop them recurring (for example, adding a data profiling step to future projects after migration surprises).

## Honest dashboards

Dashboards should show **trends and forecasts**, not just today's numbers; use agreed thresholds for RAG; show the data behind ratings; and avoid vanity metrics (tasks closed, hours logged). The point is to trigger decisions, not to look good.

## Common mistakes

- **Monitoring only cost**, missing schedule and scope signals.
- **Ignoring scope growth** in progress reports.
- **"We'll catch up later"** without a concrete plan.
- **Corrective action by overtime** as the default.
- **Changing the baseline** silently to make the project look on track.

## Try it

Your burn-up shows the team completing 12 points a week with 96 points remaining and a release date 6 weeks away. What do you report and propose?

Possible answer: at 12 points a week, 96 points need 8 weeks, so the release is about 2 weeks late on current scope. Propose options to the product owner and sponsor: move the date by 2 weeks, or cut or defer about 24 points of lower-priority scope to keep the date, or a mix; and check what's limiting velocity (blockers, unplanned work).

## Summary

- Monitor schedule, cost, scope, quality, risk, team and stakeholders against the baseline, using trends and forecasts.
- Burn-up charts show progress and scope growth and support date forecasts.
- Act on deviations by finding causes, generating options and deciding at the right level; dashboards should trigger decisions, not hide problems.

## Key terms

- **Monitoring and control:** Tracking performance and acting on deviations.
- **Burn-up chart:** Completed work and total scope plotted over time.
- **Velocity:** Work completed per iteration.
- **Corrective action:** Action to fix a current deviation.
- **Preventive action:** Action to stop a deviation recurring.
