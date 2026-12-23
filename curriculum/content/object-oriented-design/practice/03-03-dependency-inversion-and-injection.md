---
title: Apply SOLID to a messy class
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Take a "god class" (your own old code, an open-source example, or write one deliberately: an `OrderProcessor` that validates, prices with discount if/elif chains, saves with raw SQL, charges a card via HTTP, sends emails and logs, all with `datetime.now()` inside).

1. Identify SOLID violations, naming each principle and the evidence.
2. Refactor step by step into focused classes: validation, pricing rules (OCP), ports for repository, payment, notification and clock (DIP), with small interfaces (ISP).
3. Wire everything in a composition root.
4. Write unit tests for pricing and the use case using fakes, and keep the behaviour identical (characterisation tests first).
5. Commit in small steps and describe the sequence.

## What to hand in

A link to the repository history and a text answer listing violations, refactoring steps and the final structure.

## How it's graded

| Criterion | Points |
| --- | --- |
| Accurate identification of violations | 4 |
| Correct application of SRP, OCP, ISP and DIP | 7 |
| Composition root | 2 |
| Tests, including characterisation tests | 5 |
| Small-step history | 2 |
