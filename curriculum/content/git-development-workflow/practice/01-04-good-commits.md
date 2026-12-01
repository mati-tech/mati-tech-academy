---
title: Start a project with a clean history
kind: homework
submit: text
points: 10
minutes: 45
---

## Task

Put a small project of your own under version control, with a history someone else would enjoy reading. It can be code (a script from the Python course, a page from Web Foundations), notes, or configuration files.

1. Create a new repository and make an initial commit.
2. Make **at least six more commits**, each containing **one** logical change. Include at least:
   - one commit where you staged only **some** of your changed files;
   - one commit where you used `git add -p` to stage only part of a file;
   - one commit with a message **body** explaining why the change was made;
   - one commit you fixed with `git commit --amend` (wrong message or a forgotten file).
3. Read your diff (`git diff` and `git diff --staged`) before every commit.
4. Run `git log --oneline` and `git log --stat -3`.

## What to hand in

The output of `git log --oneline`, the output of `git log --stat -3`, and two or three sentences on which commit was hardest to keep focused, and why.

## How it's graded

| Criterion | Points |
| --- | --- |
| At least seven commits, each one logical change | 3 |
| Messages follow the conventions (short imperative summary; body where useful) | 3 |
| Selective staging and `add -p` used | 2 |
| An amend shown and explained | 1 |
| Thoughtful reflection | 1 |
