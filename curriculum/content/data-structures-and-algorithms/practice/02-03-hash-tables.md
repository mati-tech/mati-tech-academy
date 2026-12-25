---
title: Build a hash map
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Implement a hash map class with `put`, `get`, `delete`, `__len__` and iteration, using either chaining or open addressing (linear probing with tombstones for deletion), and automatic resizing at a load factor you choose.
2. Write tests, including random operations compared against Python's `dict` (thousands of operations with a fixed seed).
3. Measure average and maximum probe or chain lengths at several load factors and with a deliberately bad hash function.
4. Use your map to solve a practical task (for example counting word frequencies in a book from Project Gutenberg) and compare speed with `dict` and `collections.Counter`.

## What to hand in

A link to your code and tests, and a text answer with measurements and comparisons.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct implementation with resizing | 5 |
| Thorough randomised tests | 4 |
| Load factor and hash quality experiments | 3 |
| Practical comparison | 3 |
