---
title: Constraint satisfaction
module: 2
position: 3
minutes: 45
objectives:
  - Model problems as CSPs
  - Solve with backtracking and propagation
  - Apply CSPs to scheduling
skills: [ai-search-reasoning]
sources:
  - title: "Russell and Norvig: AIMA, chapter 6 (constraint satisfaction problems)"
    url: https://aima.cs.berkeley.edu/
  - title: "Google OR-Tools: CP-SAT solver"
    url: https://developers.google.com/optimization/cp/cp_solver
  - title: "Mackworth: Consistency in networks of relations (Artificial Intelligence, 1977)"
    url: https://doi.org/10.1016/0004-3702(77)90007-8
---

## Why this matters

Timetables, rosters, seating plans, configuration of products, frequency assignment for radio networks, Sudoku: many problems are about choosing values for variables so that rules are respected. Writing a custom search for each is slow and error-prone. **Constraint satisfaction problems (CSPs)** give a standard formulation, and general solvers exploit the structure of constraints to prune huge search spaces. Industrial constraint solvers (such as Google's OR-Tools CP-SAT) schedule factories, hospitals and sports leagues.

## The formulation

A CSP has **variables**, each with a **domain** of possible values, and **constraints** restricting combinations of values. A **solution** assigns every variable a value satisfying all constraints. Example: exam timetabling, where variables are exams, domains are time slots, and constraints say exams sharing students can't be at the same time.

## Solving CSPs

- **Backtracking search**: assign variables one at a time, undo when a constraint is violated.
- **Variable ordering**: **minimum remaining values** (MRV), choose the variable with the fewest legal values left ("fail first").
- **Value ordering**: **least constraining value**, the value that rules out the fewest choices for others.
- **Propagation**: **forward checking** removes inconsistent values from neighbours after each assignment; **arc consistency** (AC-3) propagates further.
- **Local search** (min-conflicts) for very large problems: start with a complete assignment and repair conflicts.

The example schedules 14 exams into 4 slots, where pairs of exams share students, comparing plain backtracking with MRV plus forward checking:

```python
import random
rng = random.Random(5)
exams = [f"E{i:02d}" for i in range(14)]
conflicts = set()
while len(conflicts) < 30:
    a, b = rng.sample(exams, 2); conflicts.add(tuple(sorted((a, b))))
neighbours = {e: {b if a == e else a for a, b in conflicts if e in (a, b)} for e in exams}
slots = ["Mon AM", "Mon PM", "Tue AM", "Tue PM"]
def plain(assign, stats):
    if len(assign) == len(exams): return assign
    var = next(e for e in exams if e not in assign)              # fixed order
    for v in slots:
        stats["tries"] += 1
        if all(assign.get(n) != v for n in neighbours[var]):
            res = plain({**assign, var: v}, stats)
            if res: return res
    stats["backtracks"] += 1
    return None
def smart(assign, domains, stats):
    if len(assign) == len(exams): return assign
    var = min((e for e in exams if e not in assign), key=lambda e: (len(domains[e]), -len(neighbours[e])))   # MRV, then degree
    for v in sorted(domains[var], key=lambda v: sum(v in domains[n] for n in neighbours[var] if n not in assign)):  # least constraining
        stats["tries"] += 1
        new = {e: set(d) for e, d in domains.items()}; new[var] = {v}
        for n in neighbours[var]:
            if n not in assign: new[n].discard(v)
        if all(new[n] for n in neighbours[var] if n not in assign):          # forward checking: no neighbour left empty
            res = smart({**assign, var: v}, new, stats)
            if res: return res
    stats["backtracks"] += 1
    return None
for name, solve in [("plain backtracking", lambda s: plain({}, s)), ("MRV + forward checking", lambda s: smart({}, {e: set(slots) for e in exams}, s))]:
    stats = {"tries": 0, "backtracks": 0}
    sol = solve(stats)
    ok = sol and all(sol[a] != sol[b] for a, b in conflicts)
    print(f"{name:24} solved: {bool(ok)}, values tried {stats['tries']:5d}, backtracks {stats['backtracks']:4d}")
print("timetable:", {s: [e for e in exams if sol[e] == s] for s in slots})
```

```text
plain backtracking       solved: True, values tried  1666, backtracks  409
MRV + forward checking   solved: True, values tried    14, backtracks    0
timetable: {'Mon AM': ['E03', 'E05', 'E06', 'E10'], 'Mon PM': ['E02', 'E08', 'E09', 'E11'], 'Tue AM': ['E00', 'E01', 'E12'], 'Tue PM': ['E04', 'E07', 'E13']}
```

Both find a valid timetable, but plain backtracking in a fixed order makes poor early choices and has to undo them many times; MRV and forward checking pick the most constrained exams first and detect dead ends immediately, so they need far fewer attempts. On realistic problems (hundreds of exams, rooms, invigilators, preferences) this difference decides whether a solution is found at all.

## Hard and soft constraints

Real scheduling mixes **hard constraints** (must hold: no student in two exams at once) with **soft constraints** (preferences: avoid two exams on the same day for a student). Solvers handle soft constraints by minimising penalties (constraint optimisation), often with CP-SAT, integer programming or local search.

## Common mistakes

- **Writing custom search** when a CSP solver would do.
- **Poor variable ordering** (fixed order) in hand-written solvers.
- **Treating preferences as hard constraints**, making problems unsolvable.
- **Huge domains** that could be reduced by modelling (for example, symmetry).
- **No explanation of infeasibility** for users when no solution exists.

## Try it

Model a hospital's weekly nurse roster as a CSP: what are the variables, domains, hard constraints and soft constraints?

Possible answer: variables: for each nurse and each day, the assigned shift; domains: early, late, night, off; hard constraints: each shift has its minimum staffing and required skills, no early shift right after a night shift, maximum hours per week, legal rest periods; soft constraints: nurses' requested days off, fair distribution of nights and weekends, consistent shift patterns. Solve with a constraint optimisation solver such as CP-SAT, minimising weighted soft-constraint violations.

## Summary

- CSPs model problems as variables, domains and constraints; general solvers exploit the structure.
- Backtracking with MRV, least-constraining values and propagation (forward checking, arc consistency) prunes huge search spaces.
- Real problems mix hard and soft constraints; constraint optimisation solvers handle both.

## Key terms

- **CSP:** Constraint satisfaction problem.
- **Domain:** The set of possible values of a variable.
- **MRV:** Minimum remaining values, choosing the most constrained variable first.
- **Forward checking:** Removing inconsistent values from neighbours after an assignment.
- **Soft constraint:** A preference whose violation is penalised rather than forbidden.
