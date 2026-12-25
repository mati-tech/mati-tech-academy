---
title: What algorithms and data structures are
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what algorithms and data structures are
  - Describe why efficiency matters as data grows
  - State an algorithm precisely
skills: [algorithm-analysis]
sources:
  - title: "Cormen, Leiserson, Rivest and Stein: Introduction to Algorithms (4th ed.)"
    url: https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/
  - title: "MIT OpenCourseWare 6.006: Introduction to Algorithms"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
  - title: "Donald Knuth: The Art of Computer Programming"
    url: https://www-cs-faculty.stanford.edu/~knuth/taocp.html
---

## Why this matters

Navigation apps find routes through road networks with millions of junctions in milliseconds. Search engines look up words among billions of pages. Banks match transactions, social networks suggest friends, compilers optimise code, and your phone's autocomplete predicts words as you type. Behind each is an **algorithm** working on a **data structure** chosen so that the work stays fast as data grows. The difference between a good and a bad choice isn't 10%; it's often the difference between a second and a week.

## Definitions

- An **algorithm** is a finite, precise sequence of steps that solves a problem for every valid input: it takes input, produces output, and always finishes.
- A **data structure** is a way of organising data in memory so that certain operations are efficient: an array gives fast access by position, a hash table fast lookup by key, a heap fast access to the minimum.
- They go together: Dijkstra's shortest-path algorithm is fast *because* it uses a priority queue; a phone book is useful *because* it's sorted.

## Why efficiency matters: a first experiment

Checking whether a list of user IDs contains duplicates, two ways:

```python
import time, random

def has_duplicates_pairs(items):          # compare every pair
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j]:
                return True
    return False

def has_duplicates_set(items):            # remember what we've seen in a hash set
    seen = set()
    for x in items:
        if x in seen: return True
        seen.add(x)
    return False

for n in (1_000, 2_000, 4_000):
    data = random.sample(range(10 * n), n)          # no duplicates: the worst case for both
    t0 = time.perf_counter(); has_duplicates_pairs(data); t_pairs = time.perf_counter() - t0
    t0 = time.perf_counter(); has_duplicates_set(data); t_set = time.perf_counter() - t0
    print(f"n = {n:5}: all pairs {t_pairs * 1e3:8.1f} ms   set {t_set * 1e3:6.2f} ms   ({t_pairs / t_set:6.0f}x)")
pairs_per_sec = (4000 * 3999 / 2) / t_pairs
print(f"estimated time for 10 million IDs: all pairs {1e7 ** 2 / 2 / pairs_per_sec / 86400:,.0f} days, "
      f"set about {t_set / 4000 * 1e7:.1f} s")
```

```text
n =  1000: all pairs     10.9 ms   set   0.05 ms   (   231x)
n =  2000: all pairs     43.4 ms   set   0.11 ms   (   381x)
n =  4000: all pairs    177.9 ms   set   0.29 ms   (   623x)
estimated time for 10 million IDs: all pairs 13 days, set about 0.7 s
```

Doubling n roughly quadruples the pairwise method's time but only doubles the set method's. At 10 million IDs, one finishes in under a second and the other would run for about two weeks, on the same computer; at 100 million, the gap becomes seconds versus years. That growth behaviour, not the speed of the machine, is what this course teaches you to analyse (lesson 1.2).

## Stating an algorithm precisely

Good algorithm descriptions specify:

1. **Input and output**: "a list of n integers; return True if any value appears twice".
2. **Steps**, in pseudocode or code, with no ambiguity.
3. **Correctness argument**: why it always gives the right answer (often using an **invariant**, a statement true at every step: "`seen` contains exactly the items before position i").
4. **Cost**: time and memory as functions of input size.

## How to study this course

Each lesson pairs a structure or technique with real uses, implementation in Python, analysis and pitfalls. Implement things yourself at least once (it's the best way to understand them), then use the language's tested library versions in real code (`list`, `dict`, `set`, `collections.deque`, `heapq`, `bisect`, `sorted`). Practise on problems: online judges (LeetCode, Codeforces, Timus) and technical interviews draw heavily on this material.

## Common mistakes

- **Testing only small inputs**, where every algorithm looks fast.
- **Assuming a faster computer fixes a slow algorithm.**
- **Ignoring memory**, which can be the real limit.
- **Reinventing library structures** in production code.
- **No correctness argument**, only "it worked on my example".

## Try it

Describe, as a precise algorithm, how to find the largest number in a list, and give an invariant that shows it's correct.

Possible answer: input: a non-empty list a of n numbers; output: the largest value. Set best = a[0]; for i from 1 to n − 1, if a[i] > best, set best = a[i]; return best. Invariant: before processing position i, best is the maximum of a[0..i−1]. It holds at the start (best = a[0]) and each step preserves it, so at the end best is the maximum of the whole list. It looks at each element once: time proportional to n.

## Summary

- Algorithms are precise, finite procedures; data structures organise data so operations are efficient; good solutions pair them.
- The choice of algorithm can change running time from seconds to years as data grows, regardless of hardware.
- Describe algorithms by input, output, steps, a correctness argument (invariants) and cost.

## Key terms

- **Algorithm:** A finite, precise procedure that solves a problem.
- **Data structure:** An organisation of data supporting efficient operations.
- **Invariant:** A property that holds at every step of an algorithm.
- **Worst case:** The input that makes an algorithm do the most work.
- **Hash set:** A structure for fast membership tests.
