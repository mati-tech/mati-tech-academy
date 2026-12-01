---
title: Install and set up Git
module: 1
position: 2
minutes: 20
objectives:
  - Install Git on Windows, macOS or Linux and check the version
  - Set your name, email and default branch name
  - Choose an editor and understand where Git's settings are stored
  - Open a terminal in a project folder, including in VS Code
skills: [git-version-control]
sources:
  - title: "Pro Git, 1.5: Installing Git"
    url: https://git-scm.com/book/en/v2/Getting-Started-Installing-Git
  - title: "Pro Git, 1.6: First-Time Git Setup"
    url: https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup
  - title: "GitHub Docs: Setting your commit email address"
    url: https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address
---

## Why this matters

Five minutes of setup now means every commit you make carries your name, uses sensible defaults, and opens in an editor you know. This lesson gets Git installed and configured on your computer.

## Install Git

| System | How |
| --- | --- |
| Windows | Download **Git for Windows** from git-scm.com and run the installer. The defaults are fine; it includes **Git Bash**, a terminal where all the commands in this course work |
| macOS | Run `git --version` in Terminal. If Git isn't installed, macOS offers to install the Command Line Developer Tools, which include it. (Or use Homebrew: `brew install git`) |
| Ubuntu or Debian | `sudo apt install git` |

Check it worked:

```bash
git --version
```

You'll see something like `git version 2.43.0`; any recent version is fine for this course.

## Tell Git who you are

Every commit records an author name and email. Set them once, for all your repositories:

```bash
git config --global user.name "Anna Kim"
git config --global user.email "anna@example.com"
```

Use your real name (or the name you want on your work) and the email you'll use for GitHub. If you'd rather keep your email private on public projects, GitHub gives every account a "noreply" address you can use instead; you'll find it in GitHub's email settings.

## Two more useful settings

Name the first branch of new repositories `main` (the name GitHub uses), and choose the editor Git opens when it needs you to write a longer message:

```bash
git config --global init.defaultBranch main
git config --global core.editor "code --wait"
```

`code --wait` uses VS Code and makes Git wait until you close the file. If you prefer another editor, use `nano` (simple, in the terminal) or leave the setting out.

Check everything:

```bash
git config --global --list
```

```text
user.name=Anna Kim
user.email=anna@example.com
init.defaultbranch=main
core.editor=code --wait
```

`--global` settings live in a file called `.gitconfig` in your home folder and apply to all your repositories. Without `--global`, a setting applies only to the repository you're in, which is handy if you use a different email for work projects.

## A terminal in your project

Git is used from a terminal, in the project's folder:

- **VS Code:** open the folder (**File → Open Folder**), then **Terminal → New Terminal**. The terminal starts in the project folder.
- **Windows:** in File Explorer, right-click inside a folder and choose **Open Git Bash here** (on Windows 11 it may be under **Show more options**).
- **macOS and Linux:** open Terminal and `cd` into the folder (Computer Fundamentals and Linux courses).

VS Code also has a **Source Control** panel that shows changes and can commit with a click. It runs the same Git commands underneath. In this course you'll use the commands, because they work everywhere and make it clear what's happening; afterwards, use whichever you like.

> [!TIP]
> `git help <command>` (for example `git help commit`) opens the full manual for any command, and `git <command> -h` shows a short summary in the terminal.

## Try it

1. Install Git and run `git --version`.
2. Set your name, email, default branch and editor, then check them with `git config --global --list`.
3. Find your `.gitconfig` file in your home folder and open it in a text editor. How does it store the settings?
4. Open a terminal in a project folder in two different ways.

## Summary

- Install Git from git-scm.com (Windows), via the developer tools or Homebrew (macOS), or with apt (Linux).
- Set `user.name` and `user.email` once with `git config --global`; consider GitHub's noreply email for privacy.
- Set `init.defaultBranch main` and an editor such as `code --wait`.
- Global settings live in `~/.gitconfig`; settings without `--global` apply to one repository.

## Key terms

- **git config:** The command that reads and changes Git's settings.
- **Global setting:** A setting that applies to all repositories of the current user.
- **Git Bash:** The terminal included with Git for Windows.
- **Default branch:** The name of the first branch Git creates in a new repository, such as main.
