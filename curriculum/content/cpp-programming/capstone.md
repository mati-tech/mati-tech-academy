---
title: "Capstone: build a command-line inventory manager in modern C++"
kind: capstone
submit: [link, text]
points: 100
minutes: 1800
---

## The brief

Build a command-line inventory manager for a small shop or warehouse in modern C++ (C++20 or later). It loads and saves products in a CSV or JSON file, supports commands such as `add`, `remove`, `sell`, `restock`, `find`, `report` and `undo`, and produces a stock report with low-stock warnings. You may choose another domain of similar size (library loans, gym bookings) if you keep the same requirements.

## Requirements

**Design and code quality (25 points)**

- A CMake project split into a library and a small `main`, with headers and source files.
- Classes with clear invariants and RAII; no owning raw pointers; `const`-correct interfaces.
- At least one template or concept and one use of `std::variant` or a small class hierarchy (for example, commands).

**Functionality (25 points)**

- All commands working, with input validated and errors reported through `std::expected` or exceptions used appropriately.
- Persistence: data survives restarts; a corrupt file produces a clear error, not a crash.
- `undo` for the last change (hint: store commands or snapshots).

**Standard library and performance (15 points)**

- Idiomatic containers, algorithms and ranges; reports built without hand-written sort or search loops.
- A benchmark or timing of `find` and `report` on 100 000 generated products, with one measured improvement.

**Testing and tools (25 points)**

- Unit tests (GoogleTest or Catch2) for the library, run with `ctest`.
- A CI workflow (GitHub Actions) that builds with warnings as errors and runs the tests under AddressSanitizer and UBSan.
- A README with build instructions and examples.

**Reflection (10 points)**

- What was hardest about ownership and error handling, a bug the tools caught, and what you'd change.

## What to hand in

A link to the repository and a text report with sample sessions, test and CI results, the benchmark and your reflection.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design and code quality | 25 |
| Functionality | 25 |
| Standard library and performance | 15 |
| Testing and tools | 25 |
| Reflection | 10 |
