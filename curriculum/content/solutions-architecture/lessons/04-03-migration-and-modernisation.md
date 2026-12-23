---
title: Migration and modernisation
module: 4
position: 3
minutes: 35
objectives:
  - Choose migration strategies (the 6 Rs)
  - Plan phased migrations like the strangler fig
  - Manage cut-over risk
skills: [solution-quality-tradeoffs, solution-requirements-design]
sources:
  - title: "AWS Prescriptive Guidance: migration strategies"
    url: https://docs.aws.amazon.com/prescriptive-guidance/latest/large-migration-guide/migration-strategies.html
  - title: "Martin Fowler: Strangler fig application"
    url: https://martinfowler.com/bliki/StranglerFigApplication.html
  - title: "Microsoft Cloud Adoption Framework: migrate"
    url: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/migrate/
---

## Why this matters

Most architecture work isn't greenfield: it's moving and modernising what exists. Data centres close, platforms reach end of support, vendors leave markets, monoliths slow teams down. "Big bang" rewrites have a poor track record (they take longer than planned while the old system keeps changing); successful migrations are incremental, reversible where possible and driven by business value.

## Strategies per application

Classify each application (the "6 Rs", sometimes 7):

| Strategy | What | When |
|---|---|---|
| **Retire** | Switch it off | Unused or duplicated (often 10–20% of a portfolio) |
| **Retain** | Leave as is for now | Recently upgraded, low value to move, or blocked by constraints |
| **Rehost** ("lift and shift") | Move as-is to new infrastructure (VMs in the cloud or a new data centre) | Fast exit from a data centre; little change |
| **Replatform** ("lift, tinker and shift") | Small changes to use managed services (managed database, containers) | Quick wins in operations cost |
| **Repurchase** | Replace with SaaS or another product | Commodity capability (lesson 3.1) |
| **Refactor / re-architect** | Redesign for cloud-native or new architecture | Differentiating systems where agility or scale justifies the cost |
| **Relocate** | Move a whole virtualised platform (for example VMware to a hosted VMware service) | Very fast moves with no OS changes |

## Planning waves

Group applications into waves by dependency and risk, starting with simpler ones to learn:

```python
apps = {  # name: (strategy, business criticality 1-3, complexity 1-3, depends on)
    "intranet wiki": ("repurchase", 1, 1, []),
    "file server": ("replatform", 2, 1, []),
    "HR portal": ("repurchase", 2, 2, ["identity"]),
    "identity (AD + SSO)": ("rehost", 3, 2, []),
    "ERP": ("rehost", 3, 3, ["identity", "database cluster"]),
    "database cluster": ("replatform", 3, 3, ["identity"]),
    "order portal": ("refactor", 3, 3, ["ERP", "database cluster"]),
    "old reporting tool": ("retire", 1, 1, []),
}
alias = {"identity": "identity (AD + SSO)"}
done, waves = set(), []
remaining = {a for a, v in apps.items() if v[0] != "retire"}
while remaining:
    ready = sorted((a for a in remaining if all(alias.get(d, d) in done for d in apps[a][3])),
                   key=lambda a: (apps[a][2] + apps[a][1]))       # simple and less critical first within a wave
    if not ready:
        raise RuntimeError("dependency cycle")
    waves.append(ready); done.update(ready); remaining -= set(ready)
print("retire first:", [a for a, v in apps.items() if v[0] == "retire"])
for i, w in enumerate(waves, 1):
    print(f"wave {i}: " + ", ".join(f"{a} [{apps[a][0]}]" for a in w))
```

```text
retire first: ['old reporting tool']
wave 1: intranet wiki [repurchase], file server [replatform], identity (AD + SSO) [rehost]
wave 2: HR portal [repurchase], database cluster [replatform]
wave 3: ERP [rehost]
wave 4: order portal [refactor]
```

Dependencies force the order: identity first, then what depends on it. In practice, also consider business calendars (no ERP move during year-end closing), team capacity and the latency between components while some are moved and others aren't.

## The strangler fig

For large systems, replace them piece by piece: put a **façade** (API gateway, reverse proxy) in front of the old system, build new functionality alongside it, and route traffic for each capability to the new implementation once it's ready, until the old system can be retired. Keep data synchronised during the transition (change data capture, dual writes with care, or events). Each step delivers value and can be rolled back by switching routing.

## Cut-over

- **Rehearse** migrations in a copy of production; measure how long data migration takes.
- **Validate data**: record counts, checksums, business totals before and after.
- **Plan rollback** with a clear decision point ("if order totals don't reconcile by 06:00, roll back").
- Choose a **window** with low business impact, and communicate it.
- Consider **parallel runs** (old and new side by side, comparing results) for financial or regulated processes.
- **Hypercare**: extra support for the first weeks.

## Common mistakes

- **Big-bang rewrites** of large systems.
- **Moving without retiring** what nobody uses.
- **Lift and shift everything**, then being surprised by cloud bills (lesson 4.2).
- **Ignoring dependencies and latency** between moved and unmoved systems.
- **No tested rollback.**

## Try it

A company must leave its rented data centre in 9 months; it runs 120 applications, including a heavily customised ERP. Outline the approach.

Possible answer: discover and inventory all applications with owners, dependencies and data volumes; classify with the 6 Rs (retire unused ones first, repurchase commodity ones as SaaS, rehost or relocate most to meet the deadline, replatform where cheap wins exist, and defer refactoring of the ERP and core systems until after the exit); plan waves by dependency (identity and network connectivity first), with pilot waves of low-risk apps; build a landing zone (network, identity, security, monitoring) in the target environment; rehearse cut-overs, especially the ERP with its year-end calendar; track progress weekly against the deadline.

## Summary

- Classify each application: retire, retain, rehost, replatform, repurchase, refactor or relocate.
- Plan waves by dependencies, risk, business calendars and capacity; use the strangler fig pattern to replace large systems incrementally.
- Rehearse cut-overs, validate data, plan and test rollback, and support users through hypercare.

## Key terms

- **6 Rs:** Common migration strategies.
- **Lift and shift (rehost):** Moving applications without changes.
- **Strangler fig pattern:** Gradually replacing a system behind a façade.
- **Migration wave:** A group of applications moved together.
- **Cut-over:** The switch from old to new.
- **Hypercare:** Intensive support after go-live.
