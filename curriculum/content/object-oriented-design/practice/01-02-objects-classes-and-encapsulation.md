---
title: Encapsulate a domain object
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

Choose a small domain object with real rules (a bank account, a booking, a meeting, a shopping cart or a course enrolment) and implement it in your OO language of choice:

1. List its invariants explicitly.
2. Implement a class with a small, meaningful public interface that enforces them; no public setters for protected state.
3. Use value objects for at least two concepts (money, time range, email, quantity).
4. Write unit tests showing valid operations and every invariant being protected.
5. Compare with an "anaemic" version (data class plus service) and explain the difference in a paragraph.

## What to hand in

A link to the code with tests and a text answer with the invariants and your comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear invariants | 3 |
| Encapsulated interface enforcing them | 5 |
| Value objects | 3 |
| Tests | 3 |
| Comparison | 1 |
