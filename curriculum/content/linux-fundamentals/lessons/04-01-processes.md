---
title: Processes
module: 4
position: 1
minutes: 25
objectives:
  - List processes with ps and watch them live with top
  - Find processes by name and stop them with kill and signals
  - Run commands in the background and manage jobs
  - Check memory and load
skills: [linux-processes-services]
sources:
  - title: "man7.org: ps(1)"
    url: https://man7.org/linux/man-pages/man1/ps.1.html
  - title: "man7.org: kill(1)"
    url: https://man7.org/linux/man-pages/man1/kill.1.html
  - title: "man7.org: signal(7)"
    url: https://man7.org/linux/man-pages/man7/signal.7.html
---

## Why this matters

A server is slow, a program has frozen, a script is stuck in an infinite loop. To deal with any of these, you need to see what's running, how much CPU and memory it uses, and how to stop it cleanly. These are daily tasks for administrators and developers alike.

## Processes

A **process** is a running program (the operating systems lesson in Computer Fundamentals). Each has:

- a **PID** (process ID), a unique number;
- a **parent** process that started it (its PPID); when you run a command in Bash, Bash is the parent;
- an **owner** (a user), whose permissions it has;
- a **state**: running, sleeping (waiting for something), stopped, or a "zombie" (finished but not yet cleaned up by its parent).

## Listing processes: ps

```bash
ps
ps aux | head -5
ps aux | grep bash
```

`ps` alone shows only processes in your current terminal. `ps aux` shows **all** processes:

| Column | Meaning |
| --- | --- |
| `USER` | The owner |
| `PID` | The process ID |
| `%CPU`, `%MEM` | Share of CPU and memory |
| `STAT` | State: `R` running, `S` sleeping, `T` stopped, `Z` zombie |
| `START`, `TIME` | When it started; total CPU time used |
| `COMMAND` | The command line |

To find a process by name, `pgrep` is simpler than `ps | grep`:

```bash
pgrep -a bash
```

## Watching live: top

```bash
top
```

`top` updates every few seconds. The header shows the **load average** (how many processes were waiting for the CPU, averaged over 1, 5 and 15 minutes), the number of tasks, and CPU and memory use. Below, processes are sorted by CPU use.

| Key in top | Does |
| --- | --- |
| **M** | Sort by memory |
| **P** | Sort by CPU |
| **k** | Kill a process (asks for its PID) |
| **q** | Quit |

**htop** is a friendlier version with colours and mouse support; install it with `sudo apt install htop`.

## Memory and load

```bash
free -h
uptime
```

`free -h` shows total, used and **available** memory. "Available" is what matters: Linux uses free RAM as a disk cache and gives it back when programs need it, so a small "free" number isn't a problem in itself. `uptime` shows how long the system has been running and the load averages. A load average higher than the number of CPU cores (see `nproc`) for a long time means the machine is overloaded.

## Stopping processes: signals

You stop a process by sending it a **signal**:

```bash
sleep 300 &
pgrep -a sleep
kill %1
```

| Signal | Number | Meaning |
| --- | --- | --- |
| `SIGTERM` | 15 | "Please stop": the default for `kill`; the program can save its work and exit cleanly |
| `SIGKILL` | 9 | "Stop now": the kernel ends it immediately; no clean-up |
| `SIGINT` | 2 | What **Ctrl + C** sends |
| `SIGHUP` | 1 | "Hang up"; many services reload their configuration on it |

```bash
kill 12345
kill -9 12345
pkill firefox
```

- `kill PID` sends SIGTERM. Always try this first.
- `kill -9 PID` sends SIGKILL, only if the process ignores SIGTERM. Unsaved data is lost.
- `pkill name` signals processes by name. Be careful: it matches every process with that name.

You can only signal your own processes; other users' processes need `sudo`.

## Background jobs

A command that takes a long time blocks your terminal. Add `&` to run it in the **background**:

```bash
sleep 60 &
jobs
kill %1
```

| Action | How |
| --- | --- |
| Start in the background | `command &` |
| List your terminal's jobs | `jobs` |
| Suspend the current command | **Ctrl + Z** |
| Continue it in the background / foreground | `bg` / `fg` |
| Refer to a job | `%1`, `%2` (for example `kill %1`, `fg %2`) |

Background jobs belong to your terminal session: when you log out, they usually stop. Long-running programs on servers should run as **services** (next lesson).

## Example: a runaway script

A colleague says the server is slow.

```bash
uptime
top
```

`uptime` shows a load average of 4.0 on a 2-core machine, and `top` shows a Python script using 99% CPU. `ps aux | grep report.py` shows it's owned by `ivan` and started yesterday. After checking with Ivan, `sudo kill <PID>` stops it cleanly, and the load drops.

## Try it

1. Run `sleep 500 &` twice, then `jobs` and `pgrep -a sleep`. Stop one with `kill %1` and the other with `kill` and its PID.
2. Open `top`, sort by memory with **M**, and note the three processes using the most memory. Quit with **q**.
3. Run `nproc` and `uptime`. Is your system overloaded?

## Summary

- A process is a running program with a PID, a parent, an owner and a state.
- `ps aux` lists all processes; `pgrep -a name` finds them; `top` (or `htop`) shows them live.
- `free -h` (look at "available") and `uptime` (load average compared with `nproc`) show the system's health.
- `kill PID` sends SIGTERM (clean stop); `kill -9` sends SIGKILL (last resort); `pkill` works by name.
- `&`, `jobs`, Ctrl + Z, `bg` and `fg` manage background jobs.

## Key terms

- **Process:** A running program.
- **PID:** The unique number of a process.
- **Signal:** A message sent to a process, such as SIGTERM or SIGKILL.
- **Load average:** The average number of processes waiting to run over 1, 5 and 15 minutes.
- **Background job:** A command running in the background of a terminal session.
