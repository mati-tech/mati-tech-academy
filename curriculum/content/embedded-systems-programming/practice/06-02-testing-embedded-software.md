---
title: Test-driven firmware module
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Write a reusable C module `moving_average.c/.h` for smoothing sensor readings, developed with tests on your PC first.

1. API: `void ma_init(MovingAverage *m)`, `void ma_add(MovingAverage *m, uint16_t sample)`, `uint16_t ma_value(const MovingAverage *m)` and `uint8_t ma_count(const MovingAverage *m)`, with a fixed window of 8 samples stored in a ring buffer (no dynamic allocation).
2. Before implementing, write at least eight tests: empty average, one sample, fewer than 8 samples, exactly 8, more than 8 (oldest dropped), maximum values (1023 × 8 must not overflow your sum type), alternating values, and reset with `ma_init`.
3. Implement the module so all tests pass. Compile with `-Wall -Wextra` without warnings.
4. Use the same module unchanged in an Arduino sketch that smooths a potentiometer reading and prints raw and smoothed values. Show the difference in the Serial Plotter.
5. Explain which integer types you chose and why they behave the same on the PC and on the AVR.

## What to hand in

A link to a repository with the module, tests (with output) and sketch, plus a screenshot of the plotter and your explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear API with a ring buffer and no dynamic allocation | 4 |
| At least eight meaningful tests written first | 6 |
| All tests pass, no warnings | 4 |
| Module reused unchanged on the board | 3 |
| Correct reasoning about integer types | 3 |
