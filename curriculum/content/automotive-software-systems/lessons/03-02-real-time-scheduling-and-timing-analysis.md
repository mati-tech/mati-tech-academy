---
title: Real-time scheduling and timing analysis
module: 3
position: 2
minutes: 45
objectives:
  - Apply rate-monotonic scheduling
  - Compute worst-case response times
  - Measure end-to-end latency
skills: [automotive-software-development]
sources:
  - title: "Liu and Layland: Scheduling algorithms for multiprogramming in a hard-real-time environment (JACM, 1973)"
    url: https://doi.org/10.1145/321738.321743
  - title: "Joseph and Pandya: Finding response times in a real-time system (The Computer Journal, 1986)"
    url: https://doi.org/10.1093/comjnl/29.5.390
  - title: "AUTOSAR: Specification of timing extensions"
    url: https://www.autosar.org/fileadmin/standards/R22-11/CP/AUTOSAR_TPS_TimingExtensions.pdf
---

## Why this matters

An ECU runs many tasks on one or a few cores: a 1 ms motor current loop, a 10 ms speed controller, a 20 ms communication task, a 100 ms diagnostics task, plus interrupts. It's not enough that each task is fast on its own: every task must finish before its deadline even in the worst case, when everything arrives at once. **Timing analysis** proves (or disproves) that, and **end-to-end latency** analysis checks that a chain of tasks and messages, from a sensor reading to an actuator command, stays within its budget. Missing timing is one of the most common causes of late integration problems.

## Fixed-priority scheduling

AUTOSAR OS (based on OSEK) uses **fixed-priority preemptive scheduling**: the highest-priority ready task runs, preempting lower ones.

- **Rate-monotonic priority assignment**: shorter period = higher priority; optimal among fixed-priority schemes for independent periodic tasks with deadlines equal to periods (Liu and Layland, 1973).
- **Utilisation bound**: n tasks are schedulable if total utilisation U = Σ C/T ≤ n(2^(1/n) − 1) (about 69% for many tasks). Sufficient, not necessary.
- **Response-time analysis** (Joseph and Pandya, 1986): the worst-case response time R of a task satisfies R = C + B + Σ over higher-priority tasks of ⌈R / T_j⌉ C_j, solved by iteration. The task set is schedulable if R ≤ D for every task. B is blocking from lower-priority tasks holding shared resources (bounded by the **priority ceiling protocol**).

## Analysing a task set

The example analyses an ECU's task set with response-time analysis, then adds a new feature task and blocking from a shared resource, and confirms the results with a simple simulation of the worst case (all tasks released together):

```python
import math
def rta(tasks, blocking=None):
    blocking = blocking or {}
    tasks = sorted(tasks, key=lambda t: t[1])                    # rate monotonic: shorter period first
    results = []
    for i, (name, T, C) in enumerate(tasks):
        R, B = C + blocking.get(name, 0), blocking.get(name, 0)
        while True:
            nxt = C + B + sum(math.ceil(R / Tj) * Cj for _, Tj, Cj in tasks[:i])
            if nxt == R or nxt > T: R = nxt; break
            R = nxt
        results.append((name, T, C, R, R <= T))
    return results
def simulate(tasks, horizon):
    tasks = sorted(tasks, key=lambda t: t[1]); remaining = {n: 0.0 for n, _, _ in tasks}; release = {}; worst = {n: 0.0 for n, _, _ in tasks}
    t, dt = 0.0, 0.01
    while t < horizon:
        for n, T, C in tasks:
            if abs(t / T - round(t / T)) < 1e-9: remaining[n] += C; release[n] = t
        for n, _, _ in tasks:
            if remaining[n] > 1e-9:
                remaining[n] -= dt
                if remaining[n] <= 1e-9: worst[n] = max(worst[n], t + dt - release[n])
                break
        t = round(t + dt, 2)
    return worst
base = [("CurrentLoop", 1, 0.25), ("SpeedCtrl", 5, 1.0), ("Com", 10, 1.5), ("Diag", 100, 12.0)]
def show(label, tasks, blocking=None):
    U = sum(C / T for _, T, C in tasks); n = len(tasks)
    print(f"{label}: utilisation {U:.1%} (Liu-Layland bound for {n} tasks {n * (2 ** (1 / n) - 1):.1%})")
    for name, T, C, R, ok in rta(tasks, blocking):
        print(f"   {name:12} period {T:5} ms, WCET {C:5} ms, worst-case response {R:6.2f} ms  {'OK' if ok else 'DEADLINE MISS'}")
show("base task set", base)
sim = simulate(base, 100)
print("   simulated worst case:", {k: round(v, 2) for k, v in sim.items()})
extended = base + [("LaneAssist", 20, 4.5)]
show("with a new 20 ms LaneAssist task", extended)
show("plus a 4 ms critical section in Diag on a buffer shared with SpeedCtrl, Com, LaneAssist", extended, blocking={"SpeedCtrl": 4, "Com": 4, "LaneAssist": 4})
```

```text
base task set: utilisation 72.0% (Liu-Layland bound for 4 tasks 75.7%)
   CurrentLoop  period     1 ms, WCET  0.25 ms, worst-case response   0.25 ms  OK
   SpeedCtrl    period     5 ms, WCET   1.0 ms, worst-case response   1.50 ms  OK
   Com          period    10 ms, WCET   1.5 ms, worst-case response   3.50 ms  OK
   Diag         period   100 ms, WCET  12.0 ms, worst-case response  30.00 ms  OK
   simulated worst case: {'CurrentLoop': 0.25, 'SpeedCtrl': 1.5, 'Com': 3.5, 'Diag': 30.0}
with a new 20 ms LaneAssist task: utilisation 94.5% (Liu-Layland bound for 5 tasks 74.3%)
   CurrentLoop  period     1 ms, WCET  0.25 ms, worst-case response   0.25 ms  OK
   SpeedCtrl    period     5 ms, WCET   1.0 ms, worst-case response   1.50 ms  OK
   Com          period    10 ms, WCET   1.5 ms, worst-case response   3.50 ms  OK
   LaneAssist   period    20 ms, WCET   4.5 ms, worst-case response  14.00 ms  OK
   Diag         period   100 ms, WCET  12.0 ms, worst-case response  77.50 ms  OK
plus a 4 ms critical section in Diag on a buffer shared with SpeedCtrl, Com, LaneAssist: utilisation 94.5% (Liu-Layland bound for 5 tasks 74.3%)
   CurrentLoop  period     1 ms, WCET  0.25 ms, worst-case response   0.25 ms  OK
   SpeedCtrl    period     5 ms, WCET   1.0 ms, worst-case response   6.25 ms  DEADLINE MISS
   Com          period    10 ms, WCET   1.5 ms, worst-case response  10.00 ms  OK
   LaneAssist   period    20 ms, WCET   4.5 ms, worst-case response  20.25 ms  DEADLINE MISS
   Diag         period   100 ms, WCET  12.0 ms, worst-case response  77.50 ms  OK
```

The base set is just under its utilisation bound and every task meets its deadline with margin; the simulation of simultaneous release reproduces the analytical worst-case response times. Adding the lane-assist task pushes utilisation above the simple bound, but response-time analysis shows the set is still schedulable: the bound is only a sufficient test. A 4 ms critical section in the diagnostic task, on a buffer the other tasks also use, finally breaks it: any of them can be blocked for up to 4 ms by a task with far lower priority, and the analysis names exactly which tasks then miss their deadlines. Fixes include shortening critical sections, priority ceilings, splitting the long task or moving work to another core.

## End-to-end latency

A function such as "brake pedal to brake pressure" crosses several tasks and buses: sensor task, CAN message, gateway, controller task, actuator. With unsynchronised periodic tasks, each stage can add up to one period of waiting plus its response time, so the worst case is much longer than the sum of execution times. AUTOSAR timing extensions and tools (such as chronSUITE, SymTA/S, Timing Architects) model these **cause–effect chains**; **logical execution time** and synchronised schedules make them predictable. Always measure on the target with tracing (ORTI/ARTI traces, hardware trace).

## Common mistakes

- **Testing average timing** instead of analysing worst cases.
- **Ignoring blocking and interrupts** in analysis.
- **Long critical sections** in low-priority tasks.
- **Assuming the utilisation bound is necessary.**
- **No end-to-end budget** for functions crossing ECUs.

## Try it

In the example, which single change would you try first to fix the deadline misses after adding blocking, and why?

Possible answer: reduce the blocking: the 4 ms critical section in the diagnostics task holding the shared buffer delays every higher-priority task that uses it. Copy data in or out of the buffer in shorter critical sections (or use lock-free double buffering), and apply the priority ceiling protocol so blocking is bounded to one critical section. That fixes the cause without changing the schedule; if it isn't enough, move LaneAssist to another core or reduce its WCET.

## Summary

- Fixed-priority preemptive scheduling with rate-monotonic priorities is standard in automotive RTOSs.
- Response-time analysis computes worst-case response times including interference and blocking; utilisation bounds are only sufficient tests.
- End-to-end latency across tasks and buses needs explicit budgets, analysis and on-target tracing.

## Key terms

- **WCET:** Worst-case execution time of a task.
- **Response time:** Time from a task's release to its completion.
- **Rate-monotonic:** Assigning higher priority to tasks with shorter periods.
- **Blocking:** Delay from a lower-priority task holding a shared resource.
- **Cause–effect chain:** The sequence of tasks and messages from a stimulus to a response.
