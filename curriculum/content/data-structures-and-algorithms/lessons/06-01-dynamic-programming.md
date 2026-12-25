---
title: Dynamic programming
module: 6
position: 1
minutes: 45
objectives:
  - Recognise overlapping subproblems
  - Build top-down and bottom-up solutions
  - Reconstruct optimal solutions
skills: [graph-and-dynamic-programming]
sources:
  - title: "Richard Bellman (1954): The theory of dynamic programming"
    url: https://www.ams.org/journals/bull/1954-60-06/S0002-9904-1954-09848-8/
  - title: "MIT 6.006: Dynamic programming (SRTBOT framework)"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
  - title: "Levenshtein (1966): Binary codes capable of correcting deletions, insertions and reversals"
    url: https://nymity.ch/sybilhunting/pdf/Levenshtein1966a.pdf
---

## Why this matters

Dynamic programming (DP) solves optimisation and counting problems that look hopeless by brute force: the minimum number of edits between two strings (spell checkers, `diff`, DNA alignment), the best set of items under a budget (knapsack, portfolio and cargo planning), the cheapest way to make change, text justification, speech recognition and parsing. The idea is simple: break a problem into overlapping subproblems, solve each once, and build the answer from them. Turning exponential searches into polynomial ones makes DP one of the most valuable techniques in algorithms.

## When DP applies

1. **Optimal substructure**: an optimal solution is built from optimal solutions of subproblems.
2. **Overlapping subproblems**: the same subproblems recur (as in naive Fibonacci, lesson 3.3).

Design steps (MIT's SRTBOT): define **subproblems**, the **relation** between them (recurrence), a **topological order** to compute them, **base cases**, how to get the **original** answer, and the **time** cost (number of subproblems × work per subproblem).

## Two styles

- **Top-down (memoisation)**: write the recursion and cache results (`@cache`).
- **Bottom-up (tabulation)**: fill a table in an order where dependencies are ready; avoids recursion limits and often saves memory.

## Edit distance and knapsack

```python
from functools import cache

def edit_distance(a, b):
    m, n = len(a), len(b)
    D = [[0] * (n + 1) for _ in range(m + 1)]          # D[i][j]: edits to turn a[:i] into b[:j]
    for i in range(m + 1): D[i][0] = i
    for j in range(n + 1): D[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            D[i][j] = min(D[i - 1][j] + 1,                 # delete a[i-1]
                          D[i][j - 1] + 1,                 # insert b[j-1]
                          D[i - 1][j - 1] + (a[i - 1] != b[j - 1]))   # keep or substitute
    ops, i, j = [], m, n                                     # walk back to reconstruct the edits
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            if a[i - 1] != b[j - 1]: ops.append(f"replace '{a[i - 1]}' with '{b[j - 1]}'")
            i, j = i - 1, j - 1
        elif i and D[i][j] == D[i - 1][j] + 1: ops.append(f"delete '{a[i - 1]}'"); i -= 1
        else: ops.append(f"insert '{b[j - 1]}'"); j -= 1
    return D[m][n], ops[::-1]

for a, b in [("kitten", "sitting"), ("algoritm", "algorithm"), ("Moskva", "Moscow")]:
    d, ops = edit_distance(a, b)
    print(f"{a} -> {b}: {d} edits: {ops}")

items = [("tent", 11, 70), ("stove", 4, 40), ("camera", 2, 90), ("books", 6, 30), ("food", 5, 85), ("chair", 7, 35), ("drone", 3, 60)]
CAP = 15                                                    # kg
@cache
def best(i, cap):                                           # best value using items[i:] within cap
    if i == len(items): return 0
    name, w, v = items[i]
    skip = best(i + 1, cap)
    take = v + best(i + 1, cap - w) if w <= cap else -1
    return max(skip, take)
chosen, cap = [], CAP
for i, (name, w, v) in enumerate(items):                    # reconstruct the choices
    if best(i, cap) != best(i + 1, cap): chosen.append(name); cap -= w
print(f"\nbest backpack value {best(0, CAP)} with {chosen} ({CAP - cap} of {CAP} kg); "
      f"{best.cache_info().currsize} subproblems solved instead of checking {2 ** len(items)} subsets")
```

```text
kitten -> sitting: 3 edits: ["replace 'k' with 's'", "replace 'e' with 'i'", "insert 'g'"]
algoritm -> algorithm: 1 edits: ["insert 'h'"]
Moskva -> Moscow: 3 edits: ["replace 'k' with 'c'", "replace 'v' with 'o'", "replace 'a' with 'w'"]

best backpack value 275 with ['stove', 'camera', 'food', 'drone'] (14 of 15 kg); 66 subproblems solved instead of checking 128 subsets
```

Edit distance fills an (m + 1) × (n + 1) table in O(m·n) and the walk back recovers the actual edits. The knapsack solution examines a few dozen (item, capacity) subproblems instead of all 128 subsets; with 100 items brute force would need 2¹⁰⁰ subsets, while DP needs at most 100 × 16 subproblems. (Knapsack DP is "pseudo-polynomial": its cost grows with the capacity value, so huge capacities need other methods.)

## Recognising DP problems

Phrases like "minimum cost", "maximum value", "number of ways", "longest/shortest subsequence", over sequences, grids, intervals or subsets with a natural "first choice, then the rest" structure. Classic families: sequences (longest increasing subsequence, edit distance, longest common subsequence), grids (path counts, minimum path sums), intervals (matrix chain, optimal parenthesisation), knapsack-type selection, and DP on trees and DAGs (shortest paths in DAGs are DP).

## Common mistakes

- **Unclear subproblem definitions** (write down exactly what `D[i][j]` means).
- **Wrong computation order** in bottom-up tables.
- **Missing base cases.**
- **Storing whole tables** when only the previous row is needed (memory).
- **Forgetting to reconstruct** the solution, not just its value.

## Try it

Using coins of 1, 3 and 4 roubles, what's the minimum number of coins for 6 roubles? Show the DP.

Possible answer: let best[x] be the minimum coins for amount x: best[0] = 0, best[x] = 1 + min(best[x − c]) over coins c ≤ x. best[1] = 1, best[2] = 2, best[3] = 1, best[4] = 1, best[5] = 2 (4 + 1), best[6] = 2 (3 + 3). A greedy "take the largest coin" approach would give 4 + 1 + 1 = 3 coins, which is wrong (lesson 6.2).

## Summary

- DP applies with optimal substructure and overlapping subproblems; define subproblems, recurrence, order, base cases, answer and cost.
- Use top-down memoisation or bottom-up tables; reconstruct solutions by walking back through choices.
- Classic DP problems include edit distance, knapsack, coin change, subsequences, grid paths and DAG shortest paths.

## Key terms

- **Dynamic programming:** Solving problems by combining solutions to overlapping subproblems.
- **Optimal substructure:** Optimal solutions contain optimal sub-solutions.
- **Memoisation / tabulation:** Top-down caching / bottom-up table filling.
- **Edit distance:** Minimum insertions, deletions and substitutions between strings.
- **Knapsack problem:** Choosing items to maximise value under a weight limit.
- **Pseudo-polynomial:** Polynomial in the numeric value of an input, not its size.
