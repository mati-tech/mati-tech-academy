---
title: Running tests in CI pipelines
module: 5
position: 1
minutes: 40
objectives:
  - Organise test stages in CI
  - Parallelise and shard suites
  - Gate merges and releases
skills: [test-pipeline-quality]
sources:
  - title: "GitHub Actions: Using a matrix for your jobs"
    url: https://docs.github.com/en/actions/using-jobs/using-a-matrix-for-your-jobs
  - title: "pytest-xdist documentation"
    url: https://pytest-xdist.readthedocs.io/
  - title: "Playwright: Sharding"
    url: https://playwright.dev/docs/test-sharding
---

## Why this matters

Tests only help if they run automatically on every change and their results decide what happens next. **Continuous integration** (CI) runs the suite on each push and pull request; **quality gates** block merges and releases when important checks fail. As suites grow, slow pipelines become the bottleneck: developers wait, batch changes, or skip tests. Structuring stages, running tests in parallel and sharding across machines keep feedback fast.

## Pipeline stages

```text
on push / pull request:
  stage 1 (≤ 5 min):  lint, type checks, unit tests, fast API tests          -> blocks merge
  stage 2 (≤ 15 min): integration and contract tests, build image             -> blocks merge
on merge to main:
  stage 3 (≤ 30 min): end-to-end UI tests (sharded), visual and a11y checks   -> blocks deploy
  stage 4:            deploy to staging, smoke tests, then production canary  -> automatic rollback on failure
nightly:              full cross-browser runs, mutation tests, long property runs, performance tests
```

Fail fast: run the cheapest, most likely-to-fail checks first; cache dependencies; and keep the blocking set reliable (quarantine flaky tests, lesson 3.3).

A GitHub Actions job running the unit stage in parallel on several Python versions (shown, not run here):

```text
name: tests
on: [push, pull_request]
jobs:
  unit:
    runs-on: ubuntu-latest
    strategy:
      matrix: { python: ["3.12", "3.13"] }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "${{ matrix.python }}", cache: pip }
      - run: pip install -r requirements-dev.txt
      - run: pytest -m "not e2e" -n auto --junitxml=reports/unit.xml
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: unit-${{ matrix.python }}, path: reports/ }
```

## Parallelising and sharding

- **Within a machine**: pytest-xdist (`-n auto`) runs tests on all CPU cores; Playwright runs workers in parallel.
- **Across machines**: **shard** the suite into N parts run by N CI jobs. Splitting by file count is easy but uneven; splitting by **recorded durations** balances the shards.
- Parallel tests must be **isolated** (lesson 2.2): no shared accounts or data.

The example takes recorded durations of an end-to-end suite and compares naive splitting by count with duration-based greedy balancing (longest tests first, each to the least-loaded shard):

```python
import random, heapq
random.seed(5)
durations = {f"test_e2e_{i:03d}": round(random.lognormvariate(2.2, 0.8), 1) for i in range(120)}   # seconds, recorded from past runs
total = sum(durations.values())
def by_count(tests, n):
    names = sorted(tests); size = -(-len(names) // n)
    return [names[i:i + size] for i in range(0, len(names), size)]
def by_duration(tests, n):
    shards = [(0.0, i, []) for i in range(n)]; heapq.heapify(shards)
    for name, d in sorted(tests.items(), key=lambda kv: -kv[1]):
        load, i, items = heapq.heappop(shards); items.append(name); heapq.heappush(shards, (load + d, i, items))
    return [items for _, _, items in sorted(shards, key=lambda s: s[1])]
print(f"{len(durations)} tests, {total / 60:.1f} min if run serially")
for n in (4, 8):
    for name, split in [("by count", by_count), ("by duration", by_duration)]:
        loads = [sum(durations[t] for t in shard) for shard in split(durations, n)]
        print(f"{n} shards {name:12}: wall time {max(loads) / 60:4.1f} min (slowest shard), fastest shard {min(loads) / 60:4.1f} min")
```

```text
120 tests, 27.6 min if run serially
4 shards by count    : wall time  8.2 min (slowest shard), fastest shard  5.6 min
4 shards by duration : wall time  6.9 min (slowest shard), fastest shard  6.9 min
8 shards by count    : wall time  4.9 min (slowest shard), fastest shard  2.6 min
8 shards by duration : wall time  3.5 min (slowest shard), fastest shard  3.4 min
```

Duration-based sharding brings the wall time close to the ideal (total divided by shards), while splitting by count leaves one unlucky shard much slower, and the pipeline waits for the slowest. Tools record durations automatically (pytest-split, Playwright's sharding with reports, CI providers' test-splitting features).

## Gates

- **Merge gate**: required status checks on the main branch (all blocking stages green, code review approved).
- **Release gate**: end-to-end, security and performance checks before production; automatic rollback on failing smoke tests.
- Keep gates meaningful: a gate everyone bypasses is worse than none.

## Common mistakes

- **One giant stage** that takes an hour.
- **Non-blocking test results** nobody reads.
- **Parallel runs with shared test accounts.**
- **No caching**, reinstalling everything each run.
- **Bypassing gates routinely** "just this once".

## Try it

Your pull request pipeline takes 42 minutes: 3 min lint and unit, 9 min API tests, 30 min UI tests on one machine. Developers complain. Propose changes.

Possible answer: run lint and unit tests first and in parallel with the build; run API tests with pytest-xdist (likely down to 2–3 minutes); move most UI tests out of the pull request gate into the merge-to-main stage, keeping a small smoke set (5–10 critical journeys) on pull requests; shard the full UI suite by duration across 6–8 machines after merge; quarantine flaky tests. Target: under 10 minutes for pull requests, under 20 minutes after merge.

## Summary

- CI runs tests on every change in stages ordered from fast and cheap to slow and broad, with clear blocking rules.
- Parallelise within machines and shard across machines by recorded durations; isolation is a prerequisite.
- Merge and release gates turn test results into decisions; keep them fast, reliable and respected.

## Key terms

- **Continuous integration (CI):** Automatically building and testing every change.
- **Quality gate:** A required check before merging or releasing.
- **Sharding:** Splitting a suite across several machines.
- **Matrix build:** Running a job across combinations of settings.
- **Wall time:** Real elapsed time until all parallel parts finish.
