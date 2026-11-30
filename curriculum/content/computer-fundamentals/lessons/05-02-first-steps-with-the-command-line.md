---
title: First steps with the command line
module: 5
position: 2
minutes: 30
objectives:
  - Open a terminal on Windows, macOS or Linux
  - Run basic commands to see where you are, list files and move between folders
  - Create folders and a text file from the command line
skills: [command-line-basics]
sources:
  - title: "MDN: Command line crash course"
    url: https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Environment_setup/Command_line
  - title: "Microsoft Learn: cd command"
    url: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/cd
---

## Why this matters

Programmers, system administrators and security specialists use the **command line** every day. Many developer tools have no buttons at all, only commands. It looks intimidating at first, but a handful of commands covers most of what you need to start.

## What the command line is

The **command line** (also called the **terminal** or **shell**) is a text window where you type commands instead of clicking. The computer runs each command and prints the result. It's the same computer and the same files you see in your file manager, just a different way to work with them.

### Opening a terminal

| System | How to open it |
| --- | --- |
| Windows 11 | Right-click the Start button → **Terminal**. It opens **PowerShell**. |
| macOS | Applications → Utilities → **Terminal**, or search "Terminal" with Spotlight (**Cmd + Space**) |
| Ubuntu Linux | Press **Ctrl + Alt + T** |

You'll see a **prompt**, a line that ends in something like `>`, `$` or `%`, waiting for you to type. Type a command and press **Enter**.

> [!NOTE]
> The commands below work in **PowerShell** on Windows and in the terminal on macOS and Linux. In the older Windows **Command Prompt** (cmd), use `dir` instead of `ls`, and `cd` on its own instead of `pwd`.

## Five commands to start with

### Where am I? `pwd`

The terminal always works "inside" one folder, called the **current directory**. `pwd` (print working directory) shows which one:

```bash
pwd
```

You'll usually start in your home folder, for example `/Users/anna` on a Mac or `C:\Users\Anna` on Windows.

### What's here? `ls`

`ls` lists the files and folders in the current directory:

```bash
ls
```

### Move into a folder: `cd`

`cd` (change directory) moves you into another folder. `cd ..` moves up one level, to the parent folder. `cd ~` takes you back home.

```bash
cd Documents
pwd
cd ..
pwd
```

### Make a folder: `mkdir`

```bash
mkdir terminal-practice
cd terminal-practice
```

### Make a small text file and read it

```bash
echo "My first file from the terminal" > hello.txt
ls
cat hello.txt
```

`echo` prints text; `>` sends that text into a file instead of the screen; `cat` shows what's inside a file.

## Time-savers

- **Tab completion:** type the first few letters of a folder name and press **Tab**; the terminal completes it.
- **History:** press the **Up arrow** to bring back earlier commands.
- **Clear the screen:** type `clear`.
- **Spaces in names:** put the name in quotation marks, `cd "My Projects"`, or avoid spaces in names altogether.

> [!WARNING]
> Files deleted from the command line usually skip the Recycle Bin or Trash: they're gone at once. Don't run delete commands you copied from the internet unless you understand exactly what they do.

## Example: building a project folder

```bash
cd ~
mkdir -p study/computer-fundamentals/notes
cd study/computer-fundamentals/notes
echo "Lesson 14: pwd, ls, cd, mkdir, cat" > commands.txt
cat commands.txt
cd ../..
ls
```

On macOS and Linux, `mkdir -p` creates all the folders in the path at once. In PowerShell, `mkdir` already does this, so the `-p` is not needed (but doesn't hurt).

## Try it

1. Open a terminal and run `pwd`. Where are you?
2. Create a folder called `terminal-practice` in your home folder and move into it.
3. Create a file `hello.txt` containing your name, then display it with `cat`.
4. Go back up with `cd ..` and check with `ls` that the folder is there.
5. Open your file manager and find the same folder and file you just made.

## Summary

- The command line is a text interface to the same computer and files.
- `pwd` shows where you are; `ls` lists what's there; `cd` moves between folders; `cd ..` goes up.
- `mkdir` creates folders; `echo "text" > file` writes a file; `cat` shows a file.
- Use Tab to complete names and the Up arrow to repeat commands.

## Key terms

- **Terminal (shell):** A program where you type commands.
- **Prompt:** The text that shows the terminal is waiting for a command.
- **Current directory:** The folder the terminal is working in.
- **Home folder:** Your personal folder, the usual starting point.
- **Parent folder:** The folder one level up, written `..`.
