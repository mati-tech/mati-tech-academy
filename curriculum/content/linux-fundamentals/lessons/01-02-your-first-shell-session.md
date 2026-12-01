---
title: Your first shell session
module: 1
position: 2
minutes: 25
objectives:
  - Read the prompt and run commands with options and arguments
  - Move around the filesystem with pwd, ls and cd, using absolute and relative paths
  - Work faster with Tab completion, history and keyboard shortcuts
skills: [linux-shell-files]
sources:
  - title: "GNU Bash Reference Manual"
    url: https://www.gnu.org/software/bash/manual/bash.html
  - title: "man7.org: ls(1)"
    url: https://man7.org/linux/man-pages/man1/ls.1.html
  - title: "man7.org: cd (builtin) in bash(1)"
    url: https://man7.org/linux/man-pages/man1/bash.1.html
---

## Why this matters

The **shell** is a program that reads the commands you type and runs them. On Linux servers there's usually no graphical desktop at all: everything is done in the shell, often remotely. It's also extremely efficient: one line can do what takes dozens of clicks. The default shell on most distributions is **Bash**, and that's what this course uses.

## The prompt

When you open a terminal you see a **prompt**, for example:

```text
anna@laptop:~$
```

| Part | Meaning |
| --- | --- |
| `anna` | Your user name |
| `laptop` | The computer's name (hostname) |
| `~` | The current directory; `~` means your **home directory** |
| `$` | You're a normal user (`#` means you're **root**, the administrator; module 3) |

In this course, commands are shown without the prompt so you can copy them.

## Commands, options and arguments

```bash
ls
ls -l
ls -la /etc
```

A command line has three kinds of parts:

- the **command**: `ls` (list files);
- **options** that change how it works: `-l` (long format), `-a` (include hidden files). Short options can be combined: `-la` is `-l -a`. Long options use two dashes: `--all`;
- **arguments** that say what to work on: `/etc` (the folder to list).

Linux is **case-sensitive**: `ls` works, `LS` doesn't; `Notes.txt` and `notes.txt` are different files.

## Where am I? Moving around

You've seen these in Computer Fundamentals; on Linux they're your main tools.

```bash
pwd
cd /etc
pwd
ls
cd ~
cd Documents
cd ..
cd -
```

| Command | Does |
| --- | --- |
| `pwd` | Print the current (working) directory |
| `ls` | List the current directory; `ls -l` shows details; `ls -a` includes hidden files (names starting with `.`) |
| `cd /etc` | Go to `/etc` |
| `cd` or `cd ~` | Go to your home directory |
| `cd ..` | Go up one level |
| `cd -` | Go back to the previous directory |

### Absolute and relative paths

- An **absolute path** starts from the root `/`: `/home/anna/Documents/notes.txt`. It works from anywhere.
- A **relative path** starts from where you are: if you're in `/home/anna`, then `Documents/notes.txt` means the same file.
- `.` is the current directory, `..` its parent, `~` your home.

### Reading `ls -l`

```text
-rw-r--r-- 1 anna anna  2048 Nov 30 18:05 notes.txt
drwxr-xr-x 2 anna anna  4096 Nov 30 18:00 projects
```

From the left: the type and permissions (`d` means directory; the rest is module 3), the number of links, the owner, the group, the size in bytes, the date modified, and the name. `ls -lh` shows sizes as K, M and G.

## Other useful first commands

```bash
whoami
date
echo "Hello, Linux"
uname -r
clear
```

## Working faster

- **Tab completion:** type the start of a command or file name and press **Tab**. Press it twice to see all the options.
- **History:** the **Up** and **Down** arrows bring back earlier commands; `history` lists them; **Ctrl + R** searches them as you type.
- **Ctrl + C** stops the command that's running.
- **Ctrl + L** clears the screen (like `clear`).
- **Ctrl + A** / **Ctrl + E** jump to the start / end of the line.

> [!TIP]
> Use Tab all the time. It saves typing and, more importantly, prevents typos: if Tab doesn't complete a name, the file probably isn't where you think it is.

## Example: exploring your system

```bash
cd /
ls
cd /etc
ls -l hostname os-release
cat hostname
cd
pwd
```

You list the top of the filesystem, look at two files in `/etc` (where system settings live), print one of them, and return home.

## Try it

1. From your home directory, go to `/usr/bin` using an absolute path, list it, and count roughly how many commands are installed (`ls | wc -l` counts the lines; pipes come in module 5).
2. Go back home with one command. Go to `/var/log`, then back to `/usr/bin` with `cd -`.
3. Show the hidden files in your home directory. Which ones are there?

## Summary

- The prompt shows the user, host and current directory; `$` for normal users, `#` for root.
- A command line is a command, options (`-l`, `--all`) and arguments (`/etc`).
- `pwd`, `ls` and `cd` navigate; paths are absolute (from `/`) or relative (from where you are).
- `~` is home, `.` is here, `..` is up.
- Tab completion, the arrow keys, `Ctrl + R` and `Ctrl + C` make you fast.

## Key terms

- **Shell:** The program that reads and runs your commands; Bash on most Linux systems.
- **Prompt:** The text the shell shows when it's ready for a command.
- **Option:** A flag that changes how a command behaves, like `-l`.
- **Argument:** What a command works on, such as a file or folder.
- **Home directory:** Your personal folder, `/home/<user>`, written `~`.
- **Absolute path:** A path starting from the root directory `/`.
