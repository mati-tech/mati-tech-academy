---
title: Patterns in a text editor
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Build a small text-editor core (no GUI needed) that uses patterns where they solve real problems:

1. Command objects for insert, delete and replace with undo and redo.
2. Observer: views (a console view, a word counter) subscribe to document changes.
3. Strategy: pluggable spell-check or search algorithms (plain text versus regular expressions).
4. Composite: a document made of paragraphs and sections, with `word_count()` on both.
5. A decorator adding autosave or logging to the command executor.
6. Tests for each, and a short explanation of where you decided **not** to use a pattern.

## What to hand in

A link to the code and a text answer with a class diagram and your explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct command with undo/redo | 5 |
| Observer and strategy | 5 |
| Composite and decorator | 5 |
| Tests | 3 |
| Reasoning about pattern choice | 2 |
