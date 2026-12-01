---
title: Branching and merging
module: 2
position: 1
minutes: 30
objectives:
  - Explain what a branch is and why teams work on branches
  - Create, list and switch branches
  - Merge a branch with a fast-forward or a merge commit
  - Read the history graph and delete merged branches
skills: [git-branching]
sources:
  - title: "Pro Git, 3.1: Branches in a Nutshell"
    url: https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell
  - title: "Pro Git, 3.2: Basic Branching and Merging"
    url: https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging
  - title: "Git documentation: git-switch"
    url: https://git-scm.com/docs/git-switch
---

## Why this matters

You're halfway through a new feature when someone reports an urgent bug. Without branches, your half-finished work is mixed in with the code you need to fix. With branches, each piece of work lives on its own line of history: you switch to the main line, fix the bug, and switch back. Teams use branches so that **main always works**, and every change arrives there complete and reviewed.

## What a branch is

A **branch** is simply a movable label pointing to a commit. When you commit on a branch, its label moves forward to the new commit. **HEAD** tells Git which branch you're on.

```text
                     main
                      │
 2d3a81d ─ 71487e9 ─ … ─ 9309ed9
                          │
                        add-split   ← a new branch starts at the same commit
```

Because a branch is only a label, creating one is instant and costs nothing. Use them freely.

```bash
git branch
```

```text
* main
```

`git branch` lists branches; `*` marks the one you're on.

## Create a branch and work on it

Our tip calculator needs a way to split the bill between friends. Create a branch for that work and switch to it in one step:

```bash
git switch -c add-split
git branch
```

```text
Switched to a new branch 'add-split'
* add-split
  main
```

`-c` means "create". (`git switch main` switches to an existing branch. Older tutorials use `git checkout -b add-split`, which does the same.) Now add a function to `tip.py`, above the `if __name__ == "__main__":` line:

```python
def split(bill, percent, people):
    return round(total(bill, percent) / people, 2)
```

and commit it on the branch:

```bash
git add tip.py
git commit -m "Add split function"
git log --oneline --graph --all
```

```text
[add-split 16210e9] Add split function
 1 file changed, 4 insertions(+)
* 16210e9 Add split function
* 9309ed9 Show the total for a sample bill
* e6d62fe Add usage example to README
* 37528ad Add total function
* 71487e9 Round the tip to two decimals
* 2d3a81d Add tip calculator and README
```

`--graph` draws the history as a graph, and `--all` includes every branch. `main` is still at `9309ed9`; only `add-split` moved. If you switched to `main` now, the `split` function would disappear from `tip.py`, and come back when you switch to `add-split` again. Try it.

## Merging: fast-forward

The feature works, so bring it into `main`. Switch to the branch you want to merge **into**, then merge:

```bash
git switch main
git merge add-split
git log --oneline --graph
git branch -d add-split
```

```text
Switched to branch 'main'
Updating 9309ed9..16210e9
Fast-forward
 tip.py | 4 ++++
 1 file changed, 4 insertions(+)
* 16210e9 Add split function
* 9309ed9 Show the total for a sample bill
* e6d62fe Add usage example to README
* 37528ad Add total function
* 71487e9 Round the tip to two decimals
* 2d3a81d Add tip calculator and README
Deleted branch add-split (was 16210e9).
```

**Fast-forward** means `main` hadn't moved since the branch started, so Git simply moved the `main` label forward to the branch's commit. No new commit was needed. `git branch -d` deletes the label of a merged branch (the commits stay in `main`).

## Merging: a merge commit

Usually `main` **has** moved on by the time you merge, because others (or you) committed there. Let's create that situation. Start a branch for tests:

```bash
git switch -c add-tests
```

Create `test_tip.py` (you'll run these tests in module 4):

```python
from tip import tip, total


def test_tip():
    assert tip(48.50, 15) == 7.28


def test_total():
    assert total(48.50, 15) == 55.78
```

commit it, and go back to `main`:

```bash
git add test_tip.py
git commit -m "Add tests for tip and total"
git switch main
```

```text
[add-tests 9786489] Add tests for tip and total
 1 file changed, 9 insertions(+)
 create mode 100644 test_tip.py
Switched to branch 'main'
```

Meanwhile, on `main`, add a line to `README.md` about the split function and commit it:

```bash
git add README.md
git commit -m "Describe the split function in README"
git log --oneline --graph --all
```

```text
[main 0cfa474] Describe the split function in README
 1 file changed, 2 insertions(+)
* 0cfa474 Describe the split function in README
| * 9786489 Add tests for tip and total
|/  
* 16210e9 Add split function
* 9309ed9 Show the total for a sample bill
...
```

The history has **diverged**: both branches have a commit the other doesn't. Now merge:

```bash
git merge add-tests -m "Merge branch 'add-tests'"
git log --oneline --graph
```

```text
Merge made by the 'ort' strategy.
 test_tip.py | 9 +++++++++
 1 file changed, 9 insertions(+)
 create mode 100644 test_tip.py
*   f7674f9 Merge branch 'add-tests'
|\  
| * 9786489 Add tests for tip and total
* | 0cfa474 Describe the split function in README
|/  
* 16210e9 Add split function
* 9309ed9 Show the total for a sample bill
...
```

Git created a **merge commit** (`f7674f9`) with **two parents**, combining both lines of work. (Without `-m`, Git opens your editor with this message already filled in; save and close it to finish.) "ort" is the name of Git's default merge strategy. Because the two branches changed different files, Git combined them automatically. When both change the **same lines**, you get a conflict: the next lesson.

## A branch workflow

```text
git switch main                 # start from the up-to-date main branch
git switch -c short-descriptive-name
  ... edit, add, commit (several small commits) ...
git switch main
git merge short-descriptive-name
git branch -d short-descriptive-name
```

Keep branches **short-lived** (hours or days, not months): the longer a branch lives, the further it drifts from `main`, and the harder the merge. Name them after the work: `add-split`, `fix-rounding`, `update-readme`.

## Try it

1. Recreate both merges in your own tip calculator.
2. On a new branch, change `tip.py`, commit, then switch back to `main`. Open `tip.py`: what do you see? Switch back.
3. Try `git branch -d` on a branch that **isn't** merged yet. What does Git say, and why is that a useful safety check?
4. Draw the graph (on paper) of a repository where two branches are created from the same commit and both are merged back into `main` one after the other.

## Summary

- A branch is a movable label on a commit; HEAD shows which branch you're on.
- `git switch -c name` creates and switches; `git switch name` switches; `git branch` lists.
- `git merge name` (run on the target branch) merges: fast-forward when main hasn't moved, otherwise a merge commit with two parents.
- `git log --oneline --graph --all` shows the branch structure; `git branch -d` deletes merged branches.
- Keep branches short-lived and descriptively named.

## Key terms

- **Branch:** A movable pointer to a commit, representing a line of work.
- **Fast-forward merge:** A merge that only moves the branch pointer forward, without a new commit.
- **Merge commit:** A commit with two parents that combines two branches.
- **Diverged:** When two branches each have commits the other doesn't.
- **git switch:** The command for changing (and creating) branches.
