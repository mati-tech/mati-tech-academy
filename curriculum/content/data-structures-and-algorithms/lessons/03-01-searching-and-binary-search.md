---
title: Searching and binary search
module: 3
position: 1
minutes: 30
objectives:
  - Implement linear and binary search
  - Apply binary search to answers, not just arrays
  - Avoid off-by-one errors
skills: [data-structure-implementation, algorithm-analysis]
sources:
  - title: "Python documentation: bisect"
    url: https://docs.python.org/3/library/bisect.html
  - title: "Joshua Bloch (2006): Extra, extra: nearly all binary searches and mergesorts are broken"
    url: https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/
  - title: "Jon Bentley: Programming Pearls (binary search chapter)"
    url: https://www.pearsonhighered.com/program/Bentley-Programming-Pearls-2nd-Edition/PGM6567.html
---

## Why this matters

Finding things is the most common operation in computing. Linear search checks items one by one; **binary search** on sorted data halves the search space each step, finding one item among a billion in about 30 comparisons. It powers database indexes, `git bisect` (finding the commit that introduced a bug), version lookups, and a powerful problem-solving trick: binary searching for the *answer* to an optimisation question. It's also famously easy to get subtly wrong.

## Linear and binary search

- **Linear search**: O(n), works on any list.
- **Binary search**: O(log n), requires sorted data (or a monotonic condition). Keep a range [lo, hi); look at the middle; discard the half that can't contain the answer.

The safest formulation finds the **first position where a condition becomes true** (a "lower bound"):

```python
import bisect, random, math

def lower_bound(a, target):
    lo, hi = 0, len(a)                     # invariant: answer is in [lo, hi]
    while lo < hi:
        mid = (lo + hi) // 2               # in fixed-width languages use lo + (hi - lo) // 2 to avoid overflow
        if a[mid] < target: lo = mid + 1   # everything up to mid is too small
        else: hi = mid                     # mid could be the answer
    return lo                              # first index with a[i] >= target (len(a) if none)

random.seed(3)
a = sorted(random.sample(range(1_000_000), 100_000))
for t in [a[0], a[500], a[500] + 1, -5, 2_000_000]:
    assert lower_bound(a, t) == bisect.bisect_left(a, t)
print("lower_bound agrees with bisect.bisect_left on all test cases")
print(f"comparisons needed for n = {len(a):,}: about {math.ceil(math.log2(len(a)))}; for a billion: {math.ceil(math.log2(1e9))}")

# binary search on the answer: smallest daily capacity that ships all packages within D days
weights = [random.randint(1, 50) for _ in range(500)]
def days_needed(capacity):
    days, load = 1, 0
    for w in weights:
        if load + w > capacity: days, load = days + 1, 0
        load += w
    return days
D = 20
lo, hi, checks = max(weights), sum(weights), 0          # feasible answers are monotonic: bigger capacity, fewer days
while lo < hi:
    mid = (lo + hi) // 2; checks += 1
    if days_needed(mid) <= D: hi = mid
    else: lo = mid + 1
print(f"minimum capacity for {D} days: {lo} (checked {checks} candidate capacities out of {sum(weights) - max(weights) + 1})")
print(f"check: {days_needed(lo)} days at {lo}, {days_needed(lo - 1)} days at {lo - 1}")
```

```text
lower_bound agrees with bisect.bisect_left on all test cases
comparisons needed for n = 100,000: about 17; for a billion: 30
minimum capacity for 20 days: 660 (checked 14 candidate capacities out of 12828)
check: 20 days at 660, 21 days at 659
```

Writing binary search as "first index where the condition holds", with a clear invariant, avoids the classic bugs. The second example never searches an array at all: because "can we ship in D days with capacity c?" is monotonic in c, binary search finds the smallest working capacity with a dozen checks instead of trying thousands.

## Where binary search appears

- `bisect` module: insertion points in sorted lists, ranking, bucketing values (`bisect_right(breakpoints, score)` for grade boundaries).
- Database B-tree indexes (lesson 4.2) generalise it to disk pages.
- `git bisect`: find the first bad commit in log₂(n) test runs.
- Numerical methods: bisection to find roots.
- Optimisation problems with a monotonic feasibility test ("minimise the maximum").

## Common mistakes

- **Off-by-one errors**: mixing inclusive and exclusive bounds, infinite loops when `lo = mid`.
- **Integer overflow** in `(lo + hi) / 2` in C, Java or Go (the bug Joshua Bloch found in the JDK).
- **Searching unsorted data.**
- **Non-monotonic conditions** used with binary search on answers.
- **Sorting every time before one search** (O(n log n)) when a linear scan (O(n)) would do.

## Try it

You have scores 0–100 and grade boundaries [50, 65, 80, 90] for grades F, D, C, B, A. How can `bisect` assign grades, and what grade does a score of 80 get?

Possible answer: `"FDCBA"[bisect.bisect_right([50, 65, 80, 90], score)]`. For 80, `bisect_right` returns 3 (80 is placed after the existing 80), giving "B"; with `bisect_left` it would return 2 ("C"). Choosing left or right decides which grade the boundary belongs to.

## Summary

- Linear search is O(n); binary search on sorted data or monotonic conditions is O(log n).
- Write binary search as "first position where the condition is true" with a clear invariant; beware off-by-one and overflow bugs.
- Use `bisect` in Python, and binary search on answers for monotonic optimisation problems.

## Key terms

- **Linear search:** Checking items one by one.
- **Binary search:** Halving a sorted search space each step.
- **Lower bound:** The first position whose value is at least the target.
- **Monotonic predicate:** A condition that switches from false to true once.
- **Bisection:** Binary search on a numeric interval.
