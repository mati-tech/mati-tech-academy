---
title: Publish on GitHub
module: 7
position: 3
minutes: 40
objectives:
  - Install Git and put a project under version control
  - Commit changes with clear messages
  - Publish the project to GitHub and push updates
  - Write a README that explains the project
skills: [git-github-basics]
sources:
  - title: "Git: Install"
    url: https://git-scm.com/install/
  - title: "Pro Git book: Getting a Git Repository"
    url: https://git-scm.com/book/en/v2/Git-Basics-Getting-a-Git-Repository
  - title: "GitHub Docs: Adding locally hosted code to GitHub"
    url: https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github
  - title: "GitHub Docs: Caching your GitHub credentials in Git"
    url: https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git
  - title: "GitHub Docs: About READMEs"
    url: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes
---

## Why this matters

**Git** records every version of your project, so you can see what changed and go back if something breaks. **GitHub** is a website that stores Git projects online, where others can see and use them. A GitHub profile with real projects is how many developers show their skills to employers, and almost every software team uses Git. The Git and GitHub course goes deeper; this lesson gets your project online.

## Words you'll need

| Term | Meaning |
| --- | --- |
| **Repository (repo)** | A project folder whose history Git tracks |
| **Commit** | A saved snapshot of the project, with a message saying what changed |
| **Staging** | Choosing which changes go into the next commit (`git add`) |
| **Remote** | A copy of the repository somewhere else, such as GitHub |
| **Push** | Send your commits to the remote |

## Step 1: install and set up Git

Install Git from the official site, [git-scm.com/install](https://git-scm.com/install/):

- **Windows:** download Git for Windows, or run `winget install --id Git.Git -e --source winget`.
- **macOS:** run `xcode-select --install`, which installs Apple's command line tools including Git, or use Homebrew.
- **Ubuntu Linux:** `sudo apt install git`.

Check it worked, then tell Git your name and email (they're attached to every commit):

```bash
git --version
git config --global user.name "Anna Petrova"
git config --global user.email "anna@example.com"
```

Use the email of your GitHub account (create a free account at github.com if you don't have one).

## Step 2: make your project a repository

In the terminal, go to your project folder and start a repository:

```bash
cd python-course/tracker
git init
```

Some files shouldn't be published: Python's cache folder, and data files with your personal information. List them in a file called `.gitignore` in the project folder:

```text
__pycache__/
expenses.csv
test_expenses.csv
```

## Step 3: your first commit

```bash
git status
git add .
git commit -m "First version of the expense tracker"
```

- `git status` shows which files are new or changed. Use it often.
- `git add .` stages every change in the folder (except ignored files).
- `git commit -m "…"` saves the snapshot with a message.

Write messages that say **what changed**, like `Add category report` or `Fix crash on empty file`. "Update" or "stuff" tells future-you nothing.

## Step 4: create the repository on GitHub and push

1. On github.com, click **New repository**. Name it (for example `expense-tracker`), choose **Public**, and **don't** tick "Add a README", .gitignore or licence, because your project already has its files.
2. GitHub shows the repository's address, like `https://github.com/your-name/expense-tracker.git`. Connect your local repository to it and push:

```bash
git branch -M main
git remote add origin https://github.com/your-name/expense-tracker.git
git push -u origin main
```

- `git branch -M main` names your branch `main`, the name GitHub uses by default.
- `git remote add origin …` saves the GitHub address under the name `origin`.
- `git push -u origin main` uploads your commits; `-u` remembers the destination, so next time `git push` is enough.

### Signing in

GitHub doesn't accept your account password on the command line. The first push asks you to sign in another way:

- **Windows:** Git for Windows includes **Git Credential Manager**, which opens your browser to sign in to GitHub and remembers it.
- **macOS and Linux:** install the **GitHub CLI** (from cli.github.com), run `gh auth login`, choose HTTPS and answer yes to authenticating Git. Git then uses those credentials.

Refresh the repository page on GitHub: your files are online.

## Step 5: write a README

A **README.md** file is the front page of your repository; GitHub shows it below the file list. Visitors want to know what the project does, why it's useful, how to run it, and who made it. It's written in **Markdown**, the same simple format these lessons use:

````markdown
# Expense tracker

A terminal program that records my spending by category and shows where the money goes.

## Features

- Add expenses with an amount, a category and a note
- Report with totals and percentages per category
- Data is saved in `expenses.csv` between runs
- Invalid input is rejected with a helpful message

## How to run

Requires Python 3.

```
python tracker.py
```

Run the tests with `python test_tracker.py`.

## What I learned

Building this project, I practised functions, dictionaries, CSV files,
exception handling and testing with assert.

Made by Anna Petrova as the final project of the mati-tech Academy Python course.
````

Add it, commit and push:

```bash
git add README.md
git commit -m "Add README"
git push
```

## The everyday cycle

From now on, every time you improve the project:

```bash
git status
git add .
git commit -m "Describe what changed"
git push
```

Small, frequent commits are better than one huge one: each is a point you can go back to.

> [!WARNING]
> Never commit passwords, API keys or other secrets. Public repositories can be read by anyone, and automated bots scan GitHub for leaked keys. If you commit a secret by mistake, change the password or key immediately; deleting the file in a later commit doesn't remove it from the history.

## Try it

Publish your project (or the expense tracker) to GitHub with a README, then make one small improvement, commit it with a clear message and push it. Check that both commits appear in the repository's history on GitHub (click the commit count above the file list).

## Summary

- Git tracks versions of a project; GitHub hosts repositories online.
- Set up once with `git config --global user.name` and `user.email`.
- `git init` starts a repository; `.gitignore` lists files to keep out.
- The cycle: `git status`, `git add .`, `git commit -m "message"`, `git push`.
- Create the GitHub repository without a README, then `git remote add origin URL` and `git push -u origin main`.
- A README explains what the project does and how to run it. Never commit secrets.

## Key terms

- **Git:** A version control system that records the history of a project.
- **GitHub:** A website that hosts Git repositories online.
- **Repository:** A project folder whose history Git tracks.
- **Commit:** A saved snapshot of the project with a message.
- **Push:** Uploading local commits to a remote repository.
- **README:** The file that introduces a project, shown on its GitHub page.
