---
title: Undoing changes
module: 2
position: 3
minutes: 30
objectives:
  - Discard uncommitted changes and unstage files with git restore
  - Undo a shared commit safely with git revert
  - Move a branch back with git reset, and explain --soft, --mixed and --hard
  - Recover "lost" commits with git reflog
skills: [git-version-control]
sources:
  - title: "Pro Git, 2.4: Undoing Things"
    url: https://git-scm.com/book/en/v2/Git-Basics-Undoing-Things
  - title: "Pro Git, 7.7: Reset Demystified"
    url: https://git-scm.com/book/en/v2/Git-Tools-Reset-Demystified
  - title: "Git documentation: git-revert"
    url: https://git-scm.com/docs/git-revert
  - title: "Git documentation: git-reflog"
    url: https://git-scm.com/docs/git-reflog
---

## Why this matters

The whole point of version control is that mistakes are recoverable. But Git has several "undo" commands, and choosing the wrong one can make things worse, especially once you share your work. This lesson gives you the right tool for each situation, and the safety net that can bring back almost anything you've committed.

## Which undo do I need?

| Situation | Command | Safe after pushing? |
| --- | --- | --- |
| Throw away changes to a file you haven't staged | `git restore <file>` | Not applicable (nothing committed) |
| Unstage a file but keep the changes | `git restore --staged <file>` | Not applicable |
| Undo a commit that others may already have | `git revert <commit>` | **Yes** |
| Remove recent commits that exist only on your computer | `git reset` | **No** |
| Get back a commit after a bad reset | `git reflog`, then `git reset` or `git switch` | Yes (it's local) |

## Discarding uncommitted changes

You added a debugging line to `tip.py` and now just want the file back as it was in the last commit:

```bash
git status --short
git restore tip.py
git status --short
```

```text
 M tip.py
```

The first `status --short` shows ` M tip.py` (modified, not staged); after `git restore`, there's no output: the working directory is clean again.

> [!WARNING]
> `git restore <file>` permanently throws away the uncommitted changes in that file. Git never saw them in a commit, so it can't bring them back.

## Unstaging

You staged `README.md` but decided its changes belong in a later commit:

```bash
git add README.md
git status --short
git restore --staged README.md
git status --short
```

```text
M  README.md
 M README.md
```

In the short format, the **left** column is the staging area and the **right** column is the working directory. `M ` (left) means staged; ` M` (right) means modified but not staged. `restore --staged` moved the change out of the staging area, and the edit is still in the file.

## Reverting a commit

Let's make a commit worth undoing. Throw away the README draft, add a check to `tip()` for negative percentages, and commit:

```bash
git restore README.md
git commit -am "Add tip percent check"
git log --oneline -3
```

```text
[main bd47b4f] Add tip percent check
 1 file changed, 2 insertions(+)
bd47b4f Add tip percent check
1537be4 Merge branch 'show-currency'
a204294 Always show two decimals in the output
```

Suppose that commit turns out to be wrong, and you've already shared it. `git revert` creates a **new commit** that does the exact opposite, leaving the history intact:

```bash
git revert --no-edit HEAD
git log --oneline -3
```

```text
[main ccd747c] Revert "Add tip percent check"
 Date: Thu Mar 5 09:03:00 2026 +0300
 1 file changed, 2 deletions(-)
ccd747c Revert "Add tip percent check"
bd47b4f Add tip percent check
1537be4 Merge branch 'show-currency'
```

Nothing was rewritten, so anyone who already has `bd47b4f` simply receives `ccd747c` next time they sync. That's why **revert is the right undo for shared branches**. You can revert any commit by its ID, not just the latest.

## Resetting a branch

`git reset` moves the current branch label **back** to an earlier commit, as if later commits never happened. `HEAD~1` means "one commit before HEAD". It comes in three strengths:

| Mode | Branch moves back | Staging area | Working directory |
| --- | --- | --- | --- |
| `--soft` | Yes | Keeps the undone changes **staged** | Unchanged |
| `--mixed` (the default) | Yes | Changes become **unstaged** | Unchanged |
| `--hard` | Yes | Reset | **Reset: uncommitted changes are lost** |

Undo the revert commit but keep its changes staged:

```bash
git reset --soft HEAD~1
git status --short
git log --oneline -2
```

```text
M  tip.py
bd47b4f Add tip percent check
1537be4 Merge branch 'show-currency'
```

The commit is gone from the history, but its change is waiting in the staging area, ready to recommit differently. Throw that staged change away too, and then remove the "Add tip percent check" commit completely:

```bash
git reset --hard HEAD
git log --oneline -3
```

```text
HEAD is now at bd47b4f Add tip percent check
bd47b4f Add tip percent check
1537be4 Merge branch 'show-currency'
a204294 Always show two decimals in the output
```

```bash
git reset --hard HEAD~1
git log --oneline -2
```

```text
HEAD is now at 1537be4 Merge branch 'show-currency'
1537be4 Merge branch 'show-currency'
a204294 Always show two decimals in the output
```

> [!WARNING]
> Never reset commits you've already pushed to a shared branch: you'd be rewriting history other people have, and the next push would be rejected or, if forced, would wipe out their work. Use `git revert` for shared commits. And be careful with `--hard`: it destroys uncommitted changes.

## The safety net: reflog

Is `bd47b4f` gone forever? No. Git keeps a private log of every position HEAD has been at, the **reflog**:

```bash
git reflog -5
```

```text
1537be4 HEAD@{0}: reset: moving to HEAD~1
bd47b4f HEAD@{1}: reset: moving to HEAD
bd47b4f HEAD@{2}: reset: moving to HEAD~1
ccd747c HEAD@{3}: revert: Revert "Add tip percent check"
bd47b4f HEAD@{4}: commit: Add tip percent check
```

There it is. Reset the branch back to it:

```bash
git reset --hard bd47b4f
git log --oneline -2
```

```text
HEAD is now at bd47b4f Add tip percent check
bd47b4f Add tip percent check
1537be4 Merge branch 'show-currency'
```

Recovered. The reflog is local to your computer and keeps entries for a long time (90 days by default), so committed work is very hard to lose for good. **Commit often**: committed work can almost always be recovered; uncommitted work often can't.

## Try it

1. Add a line to a file, then discard it with `git restore`.
2. Stage a change, unstage it with `git restore --staged`, and check both columns of `git status --short` at each step.
3. Make a commit, then undo it with `git revert`. Look at the history.
4. Make two commits, remove them with `git reset --hard HEAD~2`, then bring them back using `git reflog`.
5. What's the difference between `git reset --soft HEAD~1` and `git reset --hard HEAD~1`? When would you use each?

## Summary

- `git restore <file>` discards uncommitted changes; `git restore --staged <file>` unstages them.
- `git revert <commit>` adds a new commit that undoes an old one: the safe choice for shared history.
- `git reset` moves the branch back: `--soft` keeps changes staged, `--mixed` keeps them unstaged, `--hard` discards them. Only reset unshared commits.
- `git reflog` lists where HEAD has been, so you can recover commits after a reset.

## Key terms

- **git restore:** Restores files in the working directory or staging area.
- **git revert:** Creates a new commit that reverses the changes of an earlier commit.
- **git reset:** Moves the current branch to another commit, optionally changing the staging area and working directory.
- **HEAD~1:** The commit one step before HEAD.
- **Reflog:** A local record of where HEAD and branches have pointed.
