---
title: "Project: contribute to a team repository"
module: 4
position: 2
minutes: 75
objectives:
  - Complete a full pull request cycle in a shared repository, from issue to merged change
  - Keep a branch up to date with main and resolve a conflict with a teammate's work
  - Give and respond to code review
  - Use CI checks and branch protection as a team
skills: [git-branching, github-collaboration, continuous-integration]
sources:
  - title: "GitHub Docs: GitHub flow"
    url: https://docs.github.com/en/get-started/using-github/github-flow
  - title: "GitHub Docs: Inviting collaborators to a personal repository"
    url: https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-access-to-your-personal-repositories/inviting-collaborators-to-a-personal-repository
  - title: "GitHub Docs: About protected branches"
    url: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
---

## Why this matters

This project puts the whole course together the way it happens on a real team: issues, branches, pull requests, reviews, automated checks and the occasional conflict. Work with one to three classmates if you can. If you're on your own, the last section shows how to play both roles.

## The project

The team builds the tip calculator into a small, well-tested **bill-splitting tool**. Everyone takes one feature. Example issues:

1. Validate input: `tip()` and `split()` reject negative bills and percentages under 0 or over 100 with a clear `ValueError`, with tests.
2. Add `split_uneven(bill, percent, shares)`, where `shares` is a list like `[2, 1, 1]`, with tests.
3. Add a command-line interface: `python tip.py 48.50 15 2` prints tip, total and each person's share.
4. Improve the README: installation, usage examples, how to run the tests, how to contribute.

## Step 1: Set up the team repository (one person, 15 minutes)

1. Create a GitHub repository `tip-calculator-team` and push the tip calculator to it, including `test_tip.py`, `.gitignore` and the GitHub Actions workflow from the last lesson.
2. **Settings → Collaborators:** invite the teammates.
3. **Settings → Branches:** protect `main` with a branch protection rule or ruleset: require a pull request with at least **one approval**, and require the **test** status check to pass.
4. Create one **issue** per feature (the list above) and assign each to a teammate.

Everyone else accepts the invitation and clones the repository:

```text
git clone https://github.com/<owner>/tip-calculator-team.git
cd tip-calculator-team
```

## Step 2: Build your feature on a branch (20 minutes)

```text
git switch main
git pull
git switch -c <issue-number>-<short-name>      # for example 2-split-uneven
```

- Make **small commits** with clear messages as you go.
- Write or update **tests** for your feature, and run `pytest` before each push.
- Push your branch early (`git push -u origin <branch>`), so your work is backed up and visible.

## Step 3: Open a pull request (5 minutes)

Open a pull request into `main` with a clear title, a description of what, why and how to test, and `Closes #<issue>`. Request a review from a teammate. Watch the **test** check run; if it fails, read the log, fix locally, and push again.

## Step 4: Review each other (15 minutes)

Each person reviews at least one teammate's pull request:

- Pull their branch and run it: `git fetch`, then `git switch <their-branch>`, run `pytest` and try the feature.
- Leave at least **one line comment**, **one suggestion**, and **one thing you like**.
- Finish with **Approve** or **Request changes**, with a reason.

Authors respond to every comment: fix with new commits on the same branch, or explain politely why not.

## Step 5: Merge, and handle the conflict (15 minutes)

Merge the first approved pull request with a green check. Now the others' branches are behind `main`, and two of the features (input validation and the command-line interface, for example) probably both changed the `if __name__ == "__main__":` block or the same functions. GitHub will show **"This branch has conflicts that must be resolved"** on one of the pull requests. Fix it on your computer:

```text
git switch <your-branch>
git pull origin main          # merge the latest main into your branch
# resolve conflicts as in module 2, run pytest
git add <files>
git commit
git push
```

The pull request updates, CI runs again, and once it's green and approved it can be merged. Repeat until every feature is merged, then everyone updates their local copy:

```text
git switch main
git pull
git branch -d <your-branch>
git fetch --prune
```

Finally, one person tags the release (`git tag -a v2.0 -m "Bill-splitting tool"` and `git push origin v2.0`) and creates a **Release** on GitHub from the tag, with notes listing the merged pull requests.

## On your own?

You can do the whole project alone by playing two developers:

- Use two folders: clone the repository twice (`team-anna` and `team-ben`) and set a different `user.name` in each with `git config user.name` (no `--global`).
- Work on two features at the same time in the two folders, open both pull requests, and merge one first to create the conflict in the other.
- Review your own pull requests honestly in writing, as if they were someone else's. (GitHub won't let you approve your own pull request, so for this project use a protection rule that requires the status check but not an approval.)

## Check your work

- [ ] `main` is protected: pull requests and passing checks are required.
- [ ] Every feature arrived through a reviewed pull request linked to its issue.
- [ ] At least one conflict was resolved on a branch, with tests passing afterwards.
- [ ] The Actions tab shows green runs on `main`.
- [ ] A `v2.0` tag and a GitHub release exist.

## Summary

- Team workflow: issues, a branch per feature, small commits, early pushes, pull requests with tests and reviews.
- Branch protection with required reviews and checks keeps `main` working.
- When main moves on, merge it into your branch, resolve conflicts locally, test, and push.
- Finish with clean local branches, a tag and a release.

## Key terms

- **Collaborator:** A person given write access to a GitHub repository.
- **Issue:** A tracked task, bug or idea in a GitHub repository.
- **Required status check:** A CI check that must pass before a pull request can be merged.
- **Release:** A GitHub page that packages a tagged version with notes.
