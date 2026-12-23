---
title: Scheduling and the critical path
module: 2
position: 3
minutes: 30
objectives:
  - Build a network diagram with dependencies
  - Calculate the critical path and float
  - Create a Gantt chart and milestones
skills: [project-planning-scheduling]
sources:
  - title: "Wikipedia: Critical path method"
    url: https://en.wikipedia.org/wiki/Critical_path_method
  - title: "ProjectLibre user guide"
    url: https://www.projectlibre.com/
---

## Why this matters

"When will it be done?" depends not only on how long tasks take, but on which tasks wait for others. The **critical path** is the longest chain of dependent tasks: delay any of them and the whole project slips. Knowing it tells you where to focus attention, and where there's slack.

## Dependencies

Tasks from the WBS become **activities** with durations and **dependencies**:

- **Finish-to-start (FS)**, the most common: B can't start until A finishes (testing after building).
- **Start-to-start (SS)**: B can start once A starts (documentation alongside development).
- **Finish-to-finish (FF)**: B can't finish until A finishes.
- **Lags and leads**: waiting time between tasks (2 days for a vendor to provision access), or overlap.

Dependencies can be **mandatory** (physics or logic), **discretionary** (preferred practice), or **external** (a vendor, a regulator, another project).

## The critical path method

1. **Forward pass**: each activity's **early start (ES)** is the latest early finish of its predecessors; **early finish (EF)** = ES + duration. The project's length is the largest EF.
2. **Backward pass**: from the end, **late finish (LF)** is the earliest late start of successors; **late start (LS)** = LF − duration.
3. **Total float (slack)** = LS − ES: how long an activity can slip without delaying the project. Activities with zero float form the **critical path**.

```python
acts = {   # name: (duration in days, predecessors)
    "A Requirements": (5, []),
    "B UX design": (8, ["A Requirements"]),
    "C Hosting setup": (4, ["A Requirements"]),
    "D Backend API": (15, ["A Requirements"]),
    "E Frontend": (12, ["B UX design", "D Backend API"]),
    "F Payment integration": (6, ["D Backend API"]),
    "G Data migration": (7, ["C Hosting setup"]),
    "H Testing": (6, ["E Frontend", "F Payment integration", "G Data migration"]),
    "I Training": (3, ["B UX design"]),
    "J Go-live": (1, ["H Testing", "I Training"]),
}
es, ef = {}, {}
for a in acts:                                  # dict order is already topological here
    dur, preds = acts[a]
    es[a] = max((ef[p] for p in preds), default=0)
    ef[a] = es[a] + dur
end = max(ef.values())
ls, lf = {}, {}
for a in reversed(list(acts)):
    succs = [s for s, (_, preds) in acts.items() if a in preds]
    lf[a] = min((ls[s] for s in succs), default=end)
    ls[a] = lf[a] - acts[a][0]
print(f"{'activity':24}{'ES':>4}{'EF':>4}{'LS':>4}{'LF':>4}{'float':>7}")
for a in acts:
    print(f"{a:24}{es[a]:4}{ef[a]:4}{ls[a]:4}{lf[a]:4}{ls[a] - es[a]:7}{'  critical' if ls[a] == es[a] else ''}")
print(f"\nproject duration: {end} days; critical path: {' -> '.join(a.split()[0] for a in acts if ls[a] == es[a])}")
```

```text
activity                  ES  EF  LS  LF  float
A Requirements             0   5   0   5      0  critical
B UX design                5  13  12  20      7
C Hosting setup            5   9  21  25     16
D Backend API              5  20   5  20      0  critical
E Frontend                20  32  20  32      0  critical
F Payment integration     20  26  26  32      6
G Data migration           9  16  25  32     16
H Testing                 32  38  32  38      0  critical
I Training                13  16  35  38     22
J Go-live                 38  39  38  39      0  critical

project duration: 39 days; critical path: A -> D -> E -> H -> J
```

The critical path is Requirements → Backend API → Frontend → Testing → Go-live (39 days). UX design has 7 days of float and training 22, so they can slip a little without affecting the end date. To finish sooner, shorten **critical** activities: adding people to training would achieve nothing.

## Shortening the schedule

- **Crashing**: add resources to critical activities (overtime, extra developers). Costs money, and adding people to late software work can make it later (Brooks's law) because of onboarding and communication.
- **Fast tracking**: overlap activities that were sequential (start frontend against a mocked API). Adds risk and rework.
- **Reducing scope**: deliver fewer features first.

## Gantt charts and milestones

A **Gantt chart** shows activities as bars on a timeline with dependencies, and is the usual way to communicate a schedule. **Milestones** are zero-duration markers of significant events (design approved, pilot live, go-live). Tools: MS Project, ProjectLibre, GanttProject, Jira timeline views, or a spreadsheet for small projects. Remember to convert working days to calendar dates with holidays (in Russia, the long New Year and May holidays) and team availability.

Once approved, the schedule becomes the **schedule baseline** used to measure progress.

## Common mistakes

- **Missing dependencies**, especially external ones (vendor access, approvals).
- **Ignoring resource limits**: two critical tasks needing the same person can't run in parallel (lesson 3.1).
- **Adding people to everything** to speed up.
- **Forgetting holidays** and part-time availability.
- **Never updating** the schedule.

## Try it

In the example, the backend API grows from 15 to 20 days. What happens to the end date? If instead the UX design grows from 8 to 12 days?

Possible answer: the backend API is critical, so the end date moves by 5 days, to day 44. UX design has 7 days of float, so 4 extra days don't change the end date (its float falls to 3 days).

## Summary

- Turn work packages into activities with durations and dependencies (FS, SS, FF, lags; mandatory, discretionary, external).
- Forward and backward passes give early and late dates; zero-float activities form the critical path that sets the project's length.
- Shorten schedules by crashing, fast tracking or cutting scope on critical activities; communicate with Gantt charts and milestones and keep a baseline.

## Key terms

- **Dependency:** A logical relationship between activities.
- **Critical path:** The longest path of dependent activities; zero float.
- **Float (slack):** How much an activity can slip without delaying the project.
- **Crashing:** Adding resources to shorten critical activities.
- **Fast tracking:** Overlapping sequential activities.
- **Milestone:** A zero-duration marker of a significant event.
