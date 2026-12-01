---
title: Your first pull request
kind: lab
submit: text
points: 15
minutes: 60
---

## Task

Take your tip calculator through a complete GitHub flow on your own GitHub account.

1. Push the tip calculator to a new GitHub repository (lesson 3.1), with a `.gitignore` for Python and a `.env.example` (lesson 3.3).
2. Create two **issues**: "Show tips for common percentages" and "Reject a negative bill".
3. For each issue, create a branch, make at least two focused commits, push the branch and open a **pull request** with a clear title, a description (what, why, how to test) and `Closes #N`.
4. Review each pull request yourself in GitHub's **Files changed** view: add at least one line comment and one **suggestion**, then apply the suggestion.
5. Merge one pull request with **Create a merge commit** and the other with **Squash and merge**. Delete the branches.
6. Update your local copy: switch to `main`, pull, delete the local branches and run `git fetch --prune`.
7. Turn on a branch protection rule or ruleset for `main` that requires pull requests, then show that a direct `git push` to `main` is refused.

## What to hand in

Links to the two closed pull requests and the issues, the output of `git log --oneline --graph -10` after step 6, the refused push from step 7, and two sentences comparing the history produced by the two merge methods.

## How it's graded

| Criterion | Points |
| --- | --- |
| Repository with .gitignore and .env.example, no secrets or generated files | 2 |
| Two pull requests with clear descriptions, linked to issues that closed automatically | 4 |
| Review with a line comment and an applied suggestion | 3 |
| Both merge methods used, branches cleaned up locally and on GitHub | 3 |
| Protection rule shown working, and a sensible comparison of merge methods | 3 |
