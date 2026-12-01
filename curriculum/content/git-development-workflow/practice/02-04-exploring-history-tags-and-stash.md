---
title: Branches, a conflict and a rescue
kind: lab
submit: text
points: 15
minutes: 60
---

## Task

Use your tip calculator (or the project from the module 1 practice) to go through the situations from this module. Keep a log of the commands you run and Git's replies.

1. **Two branches.** Create `add-rounding-option` and `update-docs` from `main`. Make at least one commit on each, then merge both into `main`: one should fast-forward and one should need a merge commit. Show `git log --oneline --graph --all` before and after.
2. **A conflict.** Create a branch that changes a line, change the same line differently on `main`, and merge. Show `git status` and the conflict markers. Resolve it by **combining** both changes, finish the merge, and show the graph.
3. **An aborted merge.** Create a second conflict and abort it with `git merge --abort`. Show `git status` afterwards.
4. **Undo, safely.** Make a commit, then undo it with `git revert`. Explain in one sentence why revert (not reset) is right for a commit that's already shared.
5. **The rescue.** Make two commits, remove them with `git reset --hard HEAD~2`, then recover them using `git reflog`. Show the reflog lines you used.
6. **Release and interruption.** Tag the result `v1.1` with an annotated tag. Start a change, stash it, make an "urgent" commit on a new branch, come back and pop the stash.

## What to hand in

Your command log with the key outputs (graphs, conflict markers, reflog, tag, stash list), plus the explanation from step 4.

## How it's graded

| Criterion | Points |
| --- | --- |
| Fast-forward and merge commit both shown, with graphs | 3 |
| Conflict resolved correctly by combining both changes | 3 |
| Merge aborted cleanly | 1 |
| Revert used and explained | 2 |
| Commits recovered with reflog | 3 |
| Annotated tag and stash used correctly | 3 |
