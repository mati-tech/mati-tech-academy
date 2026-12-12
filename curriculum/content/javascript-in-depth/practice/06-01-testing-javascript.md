---
title: Test-drive a module
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Using node:test or Vitest:

1. Write tests first for a `parseDuration("1h 30m 15s")` function returning seconds (support h, m, s; reject invalid input with a clear error), then implement it until the tests pass.
2. Write tests for an async `getWeatherSummary(city, fetchWeather)` that uses an injected fetch function: success, API error, timeout (fake timers) and unknown city.
3. Measure coverage and add tests for any untested branches.
4. Introduce a deliberate bug and show the failing test output, then fix it.

## What to hand in

A link to the code and a text answer with test output, coverage summary and the bug demonstration.

## How it's graded

| Criterion | Points |
| --- | --- |
| Thorough tests for parseDuration including edge cases | 5 |
| Async tests with mocks and fake timers | 5 |
| Coverage analysis | 2 |
| Bug demonstration | 3 |
