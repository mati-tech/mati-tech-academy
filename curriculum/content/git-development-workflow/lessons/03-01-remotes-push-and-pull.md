---
title: Remotes, push and pull
module: 3
position: 1
minutes: 35
objectives:
  - Explain what a remote is and how origin and tracking branches work
  - Put a repository on GitHub and authenticate with a token, the credential manager or SSH
  - Share work with push, get others' work with fetch and pull, and clone a repository
  - Handle a rejected push when the remote has new commits
skills: [github-collaboration]
sources:
  - title: "Pro Git, 2.5: Working with Remotes"
    url: https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes
  - title: "GitHub Docs: Creating a new repository"
    url: https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository
  - title: "GitHub Docs: About authentication to GitHub"
    url: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/about-authentication-to-github
  - title: "Git documentation: git-pull"
    url: https://git-scm.com/docs/git-pull
---

## Why this matters

So far your history lives on one computer. To back it up, share it, or work with others, you connect your repository to a **remote**: another copy of the repository, usually on GitHub. Push and pull are how work moves between copies, and the moment two people push to the same branch, you'll meet the most common Git error message there is. This lesson makes sure you know exactly what it means.

## Remotes, origin and tracking

- A **remote** is a named link to another copy of the repository. By convention, the main one is called **origin**.
- **Push** sends your new commits to the remote; **fetch** downloads the remote's new commits without changing your files; **pull** is fetch followed by merging them into your branch.
- Your branch `main` **tracks** `origin/main`, Git's local record of where `main` was on the remote when you last talked to it. That's how `git status` can say "Your branch is ahead of 'origin/main' by 1 commit".

A remote is just another Git repository: it could be on GitHub, on a company server, or even in another folder on your computer.

## Putting the project on GitHub

1. Create a free account at github.com.
2. Click **New repository**, name it `tip-calculator`, and **don't** add a README or `.gitignore` (your local repository already has history).
3. GitHub shows the repository's address. Connect and push:

```text
git remote add origin https://github.com/anna/tip-calculator.git
git push -u origin main
```

`-u` (short for `--set-upstream`) makes your `main` track `origin/main`, so from now on plain `git push` and `git pull` know where to go.

### Signing in

GitHub doesn't accept your account password for Git operations. Use one of these:

| Method | How |
| --- | --- |
| **Git Credential Manager** | Included with Git for Windows (and available for macOS and Linux): the first push opens a browser window to sign in, and the credential is remembered |
| **GitHub CLI** | Install `gh`, run `gh auth login`, and it sets up Git for you |
| **Personal access token** | Create one in GitHub's developer settings and paste it when Git asks for a password |
| **SSH key** | Add your public key (Linux course, lesson 5.3) in GitHub's SSH key settings, then use the `git@github.com:anna/tip-calculator.git` address. `ssh -T git@github.com` tests it |

## Practising with a remote on your own computer

You can try everything in this lesson without GitHub, by making a **bare** repository (one with only the history, no working files, exactly like the copies on a server) and using its folder path as the remote's address. All the commands below are the same for GitHub; only the address differs.

```bash
git init --bare ~/server/tip-calculator.git
```

From your project folder, add it as `origin`, push `main`, and push your tag (tags aren't pushed automatically):

```bash
git remote add origin ~/server/tip-calculator.git
git remote -v
git push -u origin main
git push origin v1.0
```

```text
origin	/home/anna/server/tip-calculator.git (fetch)
origin	/home/anna/server/tip-calculator.git (push)
To /home/anna/server/tip-calculator.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
To /home/anna/server/tip-calculator.git
 * [new tag]         v1.0 -> v1.0
```

## A second developer: clone

Ben joins the project. He **clones** it: that downloads the whole history and sets up `origin` for him automatically. (Here, "Ben" is just another folder.)

```bash
git clone ~/server/tip-calculator.git ~/ben/tip-calculator
cd ~/ben/tip-calculator
git log --oneline -3
```

```text
Cloning into '/home/anna/ben/tip-calculator'...
done.
bd47b4f Add tip percent check
1537be4 Merge branch 'show-currency'
a204294 Always show two decimals in the output
```

Ben sets his own name for this repository only (no `--global`), improves the README, commits and pushes:

```bash
git config user.name "Ben Carter"
git config user.email "ben@example.com"
git commit -am "Explain the percent argument in README"
git push
```

```text
[main 9254c15] Explain the percent argument in README
 1 file changed, 2 insertions(+)
To /home/anna/server/tip-calculator.git
   bd47b4f..9254c15  main -> main
```

## The rejected push

Meanwhile, Anna adds a check to `split` in her own copy, commits and pushes:

```bash
cd ~/tip-calculator
git commit -am "Reject a split between zero people"
git push
```

```text
[main a66a576] Reject a split between zero people
 1 file changed, 2 insertions(+)
To /home/anna/server/tip-calculator.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '/home/anna/server/tip-calculator.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
```

Nothing is broken. Git refuses because pushing would **overwrite** Ben's commit on the remote. Anna must first get Ben's work. `git fetch` downloads it without touching her files, so she can look before merging:

```bash
git fetch
git status
git log --oneline --graph --all -4
```

```text
From /home/anna/server/tip-calculator
   bd47b4f..9254c15  main       -> origin/main
On branch main
Your branch and 'origin/main' have diverged,
and have 1 and 1 different commits each, respectively.
  (use "git pull" if you want to integrate the remote branch with yours)

nothing to commit, working tree clean
* a66a576 Reject a split between zero people
| * 9254c15 Explain the percent argument in README
|/  
* bd47b4f Add tip percent check
```

The same diverged history as in the branching lesson, except that one side is `origin/main`. Now pull:

```bash
git pull
```

```text
hint: You have divergent branches and need to specify how to reconcile them.
hint: You can do so by running one of the following commands sometime before
hint: your next pull:
hint: 
hint:   git config pull.rebase false  # merge
hint:   git config pull.rebase true   # rebase
hint:   git config pull.ff only       # fast-forward only
...
fatal: Need to specify how to reconcile divergent branches.
```

Recent Git versions ask you to choose once how `pull` should combine diverged branches. **Merge** (`pull.rebase false`) is the simplest and what this course uses; **rebase** replays your commits on top of the remote's, giving a straight history, and many teams prefer it once they're comfortable. Set the choice globally, then pull and push:

```bash
git config --global pull.rebase false
git pull --no-edit
git log --oneline --graph -4
git push
```

```text
Merge made by the 'ort' strategy.
 README.md | 2 ++
 1 file changed, 2 insertions(+)
*   f6d6917 Merge branch 'main' of /home/anna/server/tip-calculator
|\  
| * 9254c15 Explain the percent argument in README
* | a66a576 Reject a split between zero people
|/  
* bd47b4f Add tip percent check
To /home/anna/server/tip-calculator.git
   9254c15..f6d6917  main -> main
```

If both had changed the same lines, `git pull` would have stopped with a merge conflict, resolved exactly as in module 2. Finally, Ben pulls to get Anna's work. His `main` hasn't moved since his push, so it's a fast-forward:

```bash
cd ~/ben/tip-calculator
git pull
git log --oneline -3
```

```text
Updating 9254c15..f6d6917
Fast-forward
 tip.py | 2 ++
 1 file changed, 2 insertions(+)
f6d6917 Merge branch 'main' of /home/anna/server/tip-calculator
a66a576 Reject a split between zero people
9254c15 Explain the percent argument in README
```

> [!WARNING]
> When a push is rejected, **don't** use `git push --force` to make the error go away: it replaces the remote's history with yours and deletes other people's commits. Pull, resolve, then push. (If you ever truly need to force-push your **own** branch, `git push --force-with-lease` is the safer form: it refuses if someone else has pushed in the meantime.)

## Habits

- `git pull` before starting work, and before pushing.
- Push often, so others see your work and you have an off-site backup.
- Work on branches and push them too (`git push -u origin add-feature`); the next lesson turns pushed branches into pull requests.

## Try it

1. Create the bare repository and push your tip calculator to it, including the `v1.0` tag.
2. Clone it into a second folder, make a commit there, push it, and pull it into your first copy.
3. Recreate the rejected push and fix it with fetch, pull and push.
4. Create a GitHub account (if you don't have one), create an empty repository, and push your project with one of the sign-in methods. Look at the commits on github.com.
5. What's the difference between `git fetch` and `git pull`? When would you prefer fetch?

## Summary

- A remote is another copy of the repository; `origin` is the usual name; `origin/main` records where the remote's main was.
- `git remote add origin <url>` then `git push -u origin main` publishes a repository; `git clone <url>` copies one.
- Sign in to GitHub with the credential manager, `gh auth login`, a token or an SSH key, never your password.
- `fetch` downloads; `pull` downloads and merges; set `pull.rebase` once to choose merge or rebase.
- A rejected push means the remote has new commits: pull, resolve, push. Never force-push shared branches.

## Key terms

- **Remote:** A named reference to another copy of the repository.
- **origin:** The conventional name of the main remote.
- **Push / fetch / pull:** Sending commits, downloading commits, and downloading plus merging commits.
- **Tracking branch:** A local branch linked to a remote branch, such as main tracking origin/main.
- **Clone:** A complete copy of a remote repository, with its history.
- **Bare repository:** A repository with history but no working files, as used on servers.
