---
title: Test and fix a buggy library
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Write a small `string_utils` library with `split(text, delimiter)`, `trim(text)`, `to_upper(text)` and `join(parts, separator)`, set up with CMake. Add unit tests with GoogleTest or Catch2 covering normal cases and edge cases (empty strings, only delimiters, leading and trailing spaces).

Then deliberately add one memory bug (for example an off-by-one in `split`), show that AddressSanitizer reports it, fix it, and keep a test that would catch it.

## What to hand in

A link to the repository and a text answer with the test output, the trimmed sanitizer report and an explanation of the bug.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct library with CMake | 4 |
| Meaningful tests, including edge cases | 5 |
| Sanitizer report explained and bug fixed | 4 |
| Regression test kept | 2 |
