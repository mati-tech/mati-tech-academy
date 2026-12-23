---
title: Ghidra and data structures
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Write (but don't show your analysis partner) a C program with a linked list or array of structs containing at least five fields of different types, and functions to create, search and print records. Swap stripped `-O1` binaries with a partner. In Ghidra:

1. Find the functions using strings and cross-references.
2. Rename functions and variables, fix signatures.
3. Recover the struct layout (offsets, types, padding) in the Structure Editor and apply it.
4. Export cleaned decompiler output for each function.
5. Compare your recovered struct with your partner's source and explain any mistakes.

## What to hand in

A link to the exported Ghidra project or screenshots, and a text answer with the recovered struct and comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Functions found and renamed | 3 |
| Signatures fixed | 3 |
| Struct layout recovered correctly | 6 |
| Comparison and reflection | 3 |
