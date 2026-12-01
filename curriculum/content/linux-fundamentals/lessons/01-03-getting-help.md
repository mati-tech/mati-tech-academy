---
title: Getting help
module: 1
position: 3
minutes: 20
objectives:
  - Read a command's manual page with man and search the manuals
  - Use --help for a quick summary of options
  - Use tldr and other sources for practical examples
  - Find out what kind of command something is with type and which
skills: [linux-shell-files]
sources:
  - title: "man7.org: man(1)"
    url: https://man7.org/linux/man-pages/man1/man.1.html
  - title: "tldr pages"
    url: https://tldr.sh/
  - title: "GNU Bash Reference Manual: Bash builtin commands (help, type)"
    url: https://www.gnu.org/software/bash/manual/bash.html
---

## Why this matters

Linux has thousands of commands, and nobody remembers every option. Professionals don't memorise; they know how to **look things up quickly**, right in the terminal, even on a server with no browser. This lesson is the most useful one in the course: it's how you'll learn everything else.

## man: the manual

Almost every command has a **manual page**:

```bash
man ls
```

The manual opens in a viewer (the same one as `less`, module 2):

| Key | Does |
| --- | --- |
| **Space** / **b** | Next / previous page |
| **↓** / **↑** | One line down / up |
| `/word` then **Enter** | Search forward for "word"; **n** for the next match |
| **q** | Quit |

Manual pages have a standard layout: **NAME** (one line), **SYNOPSIS** (how to call it; parts in `[ ]` are optional), **DESCRIPTION**, the **options**, and often **EXAMPLES** and **SEE ALSO**.

### Sections

The manual is divided into numbered sections. The most useful are:

| Section | Contains |
| --- | --- |
| 1 | User commands (`ls`, `cp`, `grep`) |
| 5 | File formats and configuration files (`passwd`, `crontab`) |
| 8 | Administration commands (`useradd`, `ip`) |

Sometimes one name exists in several sections: `man 1 crontab` is the command, `man 5 crontab` is the file format. References like `ls(1)` mean "ls, section 1".

### Searching the manuals

```bash
man -k password
```

`man -k` (the same as `apropos`) searches the one-line descriptions of all manual pages, which is how you find a command when you know what you want to do but not its name.

> [!NOTE]
> Minimal systems (some containers and WSL images) may have manual pages removed to save space. On Ubuntu, `sudo unminimize` restores them, or read the same pages online at man7.org.

## --help: the quick summary

Most commands print a short summary of their options with `--help`:

```bash
ls --help
cp --help | head -20
```

It's faster than `man` when you only need to recall an option. (`| head -20` shows just the first 20 lines; pipes are explained in module 5.)

For commands built into Bash itself, such as `cd` and `history`, use `help`:

```bash
help cd
```

## type and which: what is this command?

```bash
type cd
type ls
which python3
```

- `type` says whether a name is a **shell builtin** (part of Bash, like `cd`), an **alias** (a shortcut, like `ls` on many systems, which is set to add colours), or a **program file**.
- `which` shows the path of the program that would run: useful when several versions are installed.

## tldr: practical examples

Manual pages are complete but long. The community **tldr** project offers short pages with the most common examples. Install the client, for example with `pipx install tldr` (or use the web version), then:

```bash
tldr tar
```

You get five or six ready-to-adapt examples, such as how to extract a `.tar.gz` file.

## When the terminal isn't enough

- Search the web with the **exact error message** in quotes, plus the command name (the troubleshooting method from Computer Fundamentals).
- Prefer official sources: the distribution's documentation (for example Ubuntu Server documentation) and project manuals.
- Be careful with commands copied from the internet, especially anything with `sudo`, `rm -rf` or `curl … | bash`: read and understand each part before you run it.

## Example: finding and learning a new command

You want to know how much disk space is free, but you don't know the command.

```bash
man -k "disk space"
df --help | head -15
df -h
```

`man -k` suggests `df` (report file system space usage); `--help` shows that `-h` means "human-readable" sizes; `df -h` gives the answer.

## Try it

1. Open `man ls`. Search for "sort" and find the option that sorts by modification time. Try it.
2. Use `man -k` to find a command that shows how long the system has been running.
3. Use `type` on `cd`, `echo`, `ls` and `pwd`. Which are builtins?

Answers: `ls -t` (add `-r` for oldest first); `uptime`; `cd`, `echo` and `pwd` are builtins in Bash (`echo` and `pwd` also exist as programs).

## Summary

- `man command` shows the full manual; search with `/`, quit with `q`; sections 1, 5 and 8 matter most.
- `man -k keyword` (`apropos`) finds commands by description.
- `command --help` gives a quick option summary; `help` covers Bash builtins.
- `type` and `which` tell you what a command name really is.
- `tldr` gives practical examples; read and understand commands from the internet before running them.

## Key terms

- **Manual page (man page):** A command's built-in documentation.
- **Section:** A numbered part of the manual, such as 1 for user commands.
- **apropos / man -k:** Searching manual page descriptions by keyword.
- **Builtin:** A command that is part of the shell itself.
- **Alias:** A shortcut name for a command.
