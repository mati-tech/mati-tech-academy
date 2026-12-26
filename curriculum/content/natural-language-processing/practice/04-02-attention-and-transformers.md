---
title: Implement self-attention
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Implement scaled dot-product attention, multi-head attention (2–4 heads) and causal masking in NumPy.
2. Add sinusoidal positional encodings and show that, without them, permuting the input permutes the output.
3. Verify your implementation against a framework (PyTorch's `scaled_dot_product_attention` or a hand-computed example).
4. Measure how runtime and memory grow with sequence length and explain the result.

## What to hand in

A link to your code, and a text answer with tests, verification and measurements.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct attention and masking | 5 |
| Positional encoding experiment | 3 |
| Verification | 4 |
| Scaling analysis | 3 |
