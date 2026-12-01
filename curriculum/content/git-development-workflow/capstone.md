---
title: "Capstone: run a small project the professional way"
kind: capstone
submit: [file, text]
points: 100
minutes: 480
---

## The brief

Take a small software project of your own (an exercise from the Python, Web or SQL courses, a tool you need, or something new) and run its development for at least a week the way a professional team does, using everything in this course. The project matters less than the workflow: we'll grade the history, the pull requests and the automation.

## Your tasks

### 1. Repository setup (15 points)

- A public GitHub repository with a useful `README.md` (what it is, how to install, run and test it), a `LICENSE` of your choice, a `.gitignore` suited to the language, and a `.env.example` if the project needs configuration.
- No secrets, generated files or virtual environments anywhere in the history.
- `main` protected: pull requests required, and the CI check required.

### 2. Planning with issues (10 points)

At least **five issues** describing features, bugs or improvements, each with a clear title and description. Use labels (such as `bug`, `enhancement`, `documentation`).

### 3. Branches, commits and pull requests (30 points)

- Every change reaches `main` through a **pull request** from its own branch, linked to an issue with `Closes #N`; at least **five** merged pull requests.
- Commits are small and focused with conventional messages (short imperative summary; a body where the reason isn't obvious).
- Each pull request has a description of what, why and how to test.
- At least one pull request has review comments that you (or a classmate) addressed with further commits.
- At least one **merge conflict** resolved in a branch, explained in the pull request.

### 4. Continuous integration (25 points)

- A GitHub Actions workflow that runs on pushes to `main` and on pull requests, with least-privilege `permissions`, and runs your automated tests (at least **eight** meaningful tests).
- At least one additional check, such as a linter, a formatter check or a dependency audit.
- Evidence of a pull request whose check **failed**, and the commit that fixed it.

### 5. Release (10 points)

An annotated tag `v1.0.0` (semantic versioning) and a GitHub release with notes summarising the merged pull requests.

### 6. Reflection (10 points)

One page: how your workflow changed during the project, the hardest Git situation you hit and how you solved it (include the commands), and what you'd change if three more people joined the project tomorrow.

## What to hand in

The repository link and the reflection. Make sure the repository's Insights, Issues, Pull requests and Actions pages are visible, since they're the evidence.

## How it's graded

| Section | Points |
| --- | --- |
| 1. Clean, protected, well-documented repository | 15 |
| 2. Clear issues with labels | 10 |
| 3. Focused commits, linked and reviewed pull requests, a resolved conflict | 30 |
| 4. CI with tests and an extra check; a failed check fixed | 25 |
| 5. Tag and release with notes | 10 |
| 6. Reflection | 10 |
| **Total** | **100** |
