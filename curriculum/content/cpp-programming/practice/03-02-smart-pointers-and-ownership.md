---
title: Ownership in a task tree
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Model a project's task tree: each `Task` has a title, owns its subtasks, and knows its parent. Choose the right ownership types: `std::unique_ptr` (or `std::vector<std::unique_ptr<Task>>`) for children and a non-owning raw pointer or `std::weak_ptr` for the parent. Implement `add_subtask`, `remove_subtask`, `print` (indented tree) and `path()` (titles from the root, e.g. `Website > Backend > Login API`).

Build the program with `-fsanitize=address` and show that removing a subtree leaks nothing.

## What to hand in

A link to the code and a text answer explaining each ownership choice, the tree output, and the sanitizer run.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct ownership types | 6 |
| Working tree operations | 5 |
| Clean sanitizer run | 2 |
| Explanation | 2 |
