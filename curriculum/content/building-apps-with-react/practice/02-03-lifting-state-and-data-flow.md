---
title: Interactive catalogue with a cart
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Extend your catalogue:

1. Search box and tag filters whose state lives in the right component; the visible list and counts are derived, not stored.
2. A cart: add, remove and change quantity, with immutable updates and a total computed during render; cart count shown in the header.
3. A checkout form (name, email, delivery city) with controlled inputs, validation shown after blur or submit, accessible labels and errors, and a "show summary" step.
4. Use a `status` value instead of contradictory booleans for the submission.
5. Write a short note on where each piece of state lives and why.

## What to hand in

A link to the repository and the note as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correctly placed, minimal state | 6 |
| Immutable cart updates and derived totals | 5 |
| Accessible, validated form | 6 |
| Explanation | 3 |
