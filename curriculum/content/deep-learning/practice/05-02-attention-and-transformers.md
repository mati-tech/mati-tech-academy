---
title: Implement attention
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Implement attention yourself and check it against PyTorch.

1. In NumPy or PyTorch (without `nn.MultiheadAttention`), write `attention(Q, K, V, causal=False, mask=None)` computing softmax(QKᵀ/√d)·V, with an optional causal mask and an optional padding mask.
2. Test it on random tensors of shape (batch=2, seq=5, d=8) and compare with `torch.nn.functional.scaled_dot_product_attention` (with and without `is_causal=True`); the maximum difference should be below 1e-5.
3. Show that without positional information, shuffling the input tokens only shuffles the outputs (permute the sequence and compare).
4. Extend it to multi-head attention with 2 heads of size 4 (split, attend, concatenate, project).
5. Measure the time for sequence lengths 256, 512, 1,024 and 2,048 and explain how it grows.

## What to hand in

A link to your code and a text answer with the comparison results from step 2, your demonstration for step 3, and the timing table with an explanation for step 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct attention with causal and padding masks | 6 |
| Matches PyTorch within tolerance | 4 |
| Order-invariance demonstrated | 3 |
| Multi-head extension | 4 |
| Timing and quadratic cost explained | 3 |
