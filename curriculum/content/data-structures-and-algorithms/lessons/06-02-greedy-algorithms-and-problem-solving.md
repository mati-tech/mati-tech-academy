---
title: Greedy algorithms and problem solving
module: 6
position: 2
minutes: 35
objectives:
  - Apply greedy choices and prove them
  - Recognise when greedy fails
  - Follow a problem-solving method
skills: [graph-and-dynamic-programming, algorithm-analysis]
sources:
  - title: "Kleinberg and Tardos: Algorithm Design (greedy algorithms)"
    url: https://www.pearson.com/en-us/subject-catalog/p/algorithm-design/P200000003259
  - title: "Huffman (1952): A method for the construction of minimum-redundancy codes"
    url: https://ieeexplore.ieee.org/document/4051119
  - title: "George Pólya: How to Solve It"
    url: https://press.princeton.edu/books/paperback/9780691164076/how-to-solve-it
---

## Why this matters

Greedy algorithms make the locally best choice at each step and never reconsider. When they work, they're simple and fast: Huffman coding (used in ZIP, PNG and JPEG), Dijkstra's and Kruskal's algorithms, scheduling the most meetings in a room, caching policies. When they don't work, they fail quietly with plausible but wrong answers. The skill is knowing the difference, proving correctness when you rely on greedy, and having a method for attacking new problems.

## When greedy works

A greedy algorithm is correct when the problem has the **greedy-choice property** (some optimal solution starts with the greedy choice) and optimal substructure. Proof techniques: **exchange argument** (swap an optimal solution's choice for the greedy one without making it worse) and **staying ahead** (greedy's partial solution is always at least as good).

```python
from functools import cache

# 1. Interval scheduling: book the most meetings in one room
meetings = [(8, 18), (9, 10), (10, 11), (11, 13), (12, 14), (13, 16), (15, 17), (16, 18)]   # (start hour, end hour)
def greedy_by(key):                                  # take meetings in 'key' order if they fit with those chosen
    chosen = []
    for s, e in sorted(meetings, key=key):
        if all(e <= a or s >= b for a, b in chosen): chosen.append((s, e))
    return sorted(chosen)
def best_count():                                    # exhaustive check, fine for 14 meetings
    n = len(meetings); best = 0
    for mask in range(1 << n):
        sel = sorted(meetings[i] for i in range(n) if mask >> i & 1)
        if all(a[1] <= b[0] for a, b in zip(sel, sel[1:])): best = max(best, len(sel))
    return best
print("meetings:", meetings)
print(f"earliest finish first: {greedy_by(lambda m: m[1])}  (optimal count: {best_count()})")
print(f"earliest start first:  {greedy_by(lambda m: m[0])}")
print(f"shortest first:        {greedy_by(lambda m: m[1] - m[0])}")

# 2. Coin change: greedy works for some coin systems, not others
def greedy_coins(amount, coins):
    out = []
    for c in sorted(coins, reverse=True):
        while amount >= c: out.append(c); amount -= c
    return out
def dp_coins(amount, coins):
    @cache
    def f(x): return 0 if x == 0 else min((1 + f(x - c) for c in coins if c <= x), default=float("inf"))
    return f(amount)
for coins, amount in [((1, 2, 5, 10, 50, 100), 138), ((1, 3, 4), 6), ((1, 15, 25), 30)]:
    g = greedy_coins(amount, coins)
    print(f"coins {coins}, amount {amount}: greedy {len(g)} coins {g}, optimal {dp_coins(amount, coins)}")
```

```text
meetings: [(8, 18), (9, 10), (10, 11), (11, 13), (12, 14), (13, 16), (15, 17), (16, 18)]
earliest finish first: [(9, 10), (10, 11), (11, 13), (13, 16), (16, 18)]  (optimal count: 5)
earliest start first:  [(8, 18)]
shortest first:        [(9, 10), (10, 11), (11, 13), (15, 17)]
coins (1, 2, 5, 10, 50, 100), amount 138: greedy 7 coins [100, 10, 10, 10, 5, 2, 1], optimal 7
coins (1, 3, 4), amount 6: greedy 3 coins [4, 1, 1], optimal 2
coins (1, 15, 25), amount 30: greedy 6 coins [25, 1, 1, 1, 1, 1], optimal 2
```

Choosing the meeting that **finishes earliest** is provably optimal (exchange argument: any optimal schedule can swap its first meeting for the earliest-finishing one), and here it books 5 meetings, matching exhaustive search. Other plausible rules do worse: starting earliest grabs the all-day meeting and books only 1; shortest-first books 4. For coins, greedy is optimal for standard currency systems like the rouble's, but fails for coin sets such as {1, 3, 4} or {1, 15, 25}, where DP is needed.

## A problem-solving method

1. **Understand**: restate the problem, inputs, outputs, constraints (sizes tell you the target complexity: n ≤ 20 allows 2ⁿ; n ≤ 10⁵ needs about n log n).
2. **Examples**: work small cases by hand, including edge cases.
3. **Brute force first**: a correct slow solution gives a reference for testing.
4. **Find structure**: sorting? hashing? a graph? overlapping subproblems (DP)? a greedy choice you can prove? binary search on the answer? two pointers or sliding windows?
5. **Analyse** time and memory; check against constraints.
6. **Implement carefully**, then **test** against the brute force on random inputs.
7. **Reflect**: could a known algorithm or library do this?

Some problems are **NP-hard** (travelling salesman, scheduling with many constraints, graph colouring): no known polynomial algorithm. Use exact methods for small inputs, heuristics, approximation algorithms with guarantees, or solvers (integer programming, SAT, constraint programming such as Google OR-Tools).

## Common mistakes

- **Trusting a greedy rule** without proof or testing.
- **Skipping the brute-force reference.**
- **Ignoring constraints** that rule out an approach.
- **Overengineering** when a simple sort or dictionary suffices.
- **Trying to find exact polynomial algorithms** for NP-hard problems instead of using solvers or heuristics.

## Try it

You must choose the most jobs to run on one machine, where each job has a deadline and takes one hour, and each job earns the same. A colleague suggests always running the job with the latest deadline first. Is that right?

Possible answer: no; the standard greedy is to process jobs in order of earliest deadline (or, equivalently, schedule each job as late as possible before its deadline in a free slot). Latest-deadline-first can waste early slots on jobs that could have waited, causing jobs with early deadlines to miss them. Check with a small counterexample and against brute force.

## Summary

- Greedy algorithms make locally optimal choices; they're correct with the greedy-choice property, proved by exchange or staying-ahead arguments.
- Greedy often fails (coin systems like {1, 3, 4}, many scheduling variants): test against brute force and use DP or search when needed.
- Solve problems methodically: understand, examples, brute force, structure, analysis, careful implementation and testing; use solvers or heuristics for NP-hard problems.

## Key terms

- **Greedy algorithm:** Builds a solution by locally best choices.
- **Greedy-choice property:** Some optimal solution starts with the greedy choice.
- **Exchange argument:** A proof technique swapping choices without loss.
- **Interval scheduling:** Choosing the most non-overlapping intervals.
- **NP-hard:** At least as hard as every problem in NP; no known polynomial algorithm.
- **Heuristic:** A practical method without an optimality guarantee.
