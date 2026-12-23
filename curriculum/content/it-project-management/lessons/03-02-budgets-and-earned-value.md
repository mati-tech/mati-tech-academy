---
title: Budgets and earned value
module: 3
position: 2
minutes: 30
objectives:
  - Build a project budget with contingency
  - Calculate earned value metrics
  - Forecast cost and schedule at completion
skills: [project-control-risk]
sources:
  - title: "Wikipedia: Earned value management"
    url: https://en.wikipedia.org/wiki/Earned_value_management
  - title: "PMI: Practice Standard for Earned Value Management (overview)"
    url: https://www.pmi.org/standards/earned-value-management
---

## Why this matters

"We've spent 60% of the budget" tells you nothing unless you know how much work is done. A project can be under budget only because it's behind schedule, and heading for a big overrun. **Earned value management (EVM)** combines scope, schedule and cost into a few numbers that show the real situation early, when there's still time to act.

## Building the budget

1. Estimate cost per work package (effort × rates, plus licences, hardware, cloud, vendors).
2. Add up the work packages: the **cost baseline**, spread over time (the **planned value** curve, often an S-curve).
3. Add the **contingency reserve** for identified risks (part of the baseline, controlled by the PM).
4. Add the **management reserve** for unknowns (outside the baseline, released by the sponsor).

Budget = cost baseline + management reserve.

## Earned value basics

At a status date:

| Term | Meaning |
|---|---|
| **PV** (planned value) | Budgeted cost of the work **planned** by now |
| **EV** (earned value) | Budgeted cost of the work actually **completed** |
| **AC** (actual cost) | What was actually **spent** |
| **BAC** (budget at completion) | Total baseline budget |

From these:

- **Schedule variance** SV = EV − PV; **schedule performance index** SPI = EV ÷ PV (below 1: behind schedule).
- **Cost variance** CV = EV − AC; **cost performance index** CPI = EV ÷ AC (below 1: over budget).
- **Estimate at completion** EAC = BAC ÷ CPI (if current cost efficiency continues).
- **To-complete performance index** TCPI = (BAC − EV) ÷ (BAC − AC): the efficiency needed on the remaining work to finish on budget.

```python
bac = 9_000_000                                         # roubles, cost baseline
packages = {   # name: (budget, planned % done by today, actual % done, actual cost so far)
    "Catalogue pages": (1_200_000, 100, 100, 1_350_000),
    "Cart and checkout": (1_800_000, 100, 70, 1_600_000),
    "Payment integration": (900_000, 60, 30, 500_000),
    "Store dashboard": (1_400_000, 40, 40, 520_000),
    "Data migration": (700_000, 20, 0, 0),
    "Testing and rollout": (3_000_000, 0, 0, 0),
}
pv = sum(b * plan / 100 for b, plan, _, _ in packages.values())
ev = sum(b * done / 100 for b, _, done, _ in packages.values())
ac = sum(cost for *_, cost in packages.values())
spi, cpi = ev / pv, ev / ac
print(f"PV {pv:,.0f}  EV {ev:,.0f}  AC {ac:,.0f}")
print(f"SV {ev - pv:+,.0f} (SPI {spi:.2f})  CV {ev - ac:+,.0f} (CPI {cpi:.2f})")
print(f"spent {ac / bac:.0%} of the budget, but only {ev / bac:.0%} of the work is done")
print(f"EAC (current efficiency continues) {bac / cpi:,.0f}  -> overrun {bac / cpi - bac:+,.0f}")
print(f"TCPI to still finish on budget: {(bac - ev) / (bac - ac):.2f}")
planned_weeks = 20
print(f"rough schedule forecast: {planned_weeks / spi:.0f} weeks instead of {planned_weeks}")
```

```text
PV 4,240,000  EV 3,290,000  AC 3,970,000
SV -950,000 (SPI 0.78)  CV -680,000 (CPI 0.83)
spent 44% of the budget, but only 37% of the work is done
EAC (current efficiency continues) 10,860,182  -> overrun +1,860,182
TCPI to still finish on budget: 1.14
rough schedule forecast: 26 weeks instead of 20
```

The project has spent 44% of the budget for 37% of the work (CPI 0.83) and is behind schedule (SPI 0.78). At current efficiency it will cost about 10.9 million instead of 9, and take about 26 weeks instead of 20. Finishing on budget would need a TCPI of about 1.14, meaning the remaining work would have to be done 14% more efficiently than planned, which is unlikely. The PM should report this now and propose options: cut scope, fix the causes of overrun in checkout and payments, or request more budget.

## Measuring "% complete" honestly

EV depends on percent-complete estimates, which are often optimistic ("90% done" for weeks). Use objective rules: **0/100** (no credit until finished), **50/50** (half at start, half at finish), or measurable milestones within a package. Agile teams use similar ideas with completed story points against plan (release burn-up charts).

## Common mistakes

- **Comparing spend only with the plan**, ignoring work done.
- **Subjective % complete.**
- **Counting the management reserve as spendable.**
- **Reporting overruns late**, hoping to catch up.
- **Ignoring committed costs** (signed purchase orders not yet invoiced).

## Try it

BAC = 2 000 000, PV = 800 000, EV = 600 000, AC = 750 000. Compute SPI, CPI and EAC, and say what they mean.

Possible answer: SPI = 0.75 (behind schedule), CPI = 0.80 (over budget: 0.80 roubles of value per rouble spent), EAC = 2 000 000 ÷ 0.8 = 2 500 000, a forecast overrun of 500 000 if nothing changes.

## Summary

- The budget is the cost baseline (with contingency) plus management reserve, spread over time as planned value.
- EVM compares planned value, earned value and actual cost: SPI and CPI show schedule and cost efficiency.
- Forecast with EAC and TCPI, measure progress objectively, and report deviations early with options.

## Key terms

- **Cost baseline:** The approved, time-phased budget.
- **Planned value (PV):** Budget for work scheduled to date.
- **Earned value (EV):** Budget for work actually completed.
- **Actual cost (AC):** Money spent to date.
- **CPI / SPI:** Cost and schedule performance indices.
- **Estimate at completion (EAC):** Forecast total cost.
