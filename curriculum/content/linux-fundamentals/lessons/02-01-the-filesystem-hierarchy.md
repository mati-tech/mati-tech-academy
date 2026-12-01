---
title: The filesystem hierarchy
module: 2
position: 1
minutes: 20
objectives:
  - Explain that Linux has one directory tree starting at /
  - Know what lives in /etc, /home, /var, /usr, /tmp, /root, /dev and /proc
  - Explain the idea that "everything is a file" and what mounting means
skills: [linux-shell-files]
sources:
  - title: "Filesystem Hierarchy Standard 3.0"
    url: https://refspecs.linuxfoundation.org/fhs
  - title: "man7.org: hier(7), description of the filesystem hierarchy"
    url: https://man7.org/linux/man-pages/man7/hier.7.html
---

## Why this matters

On Windows, files are spread across drive letters and folders such as `C:\Program Files`. Linux organises everything in **one tree**, and every distribution follows the same layout, described by the **Filesystem Hierarchy Standard** (FHS). Once you know it, you can find any configuration file or log on any Linux server: "the web server's settings are in `/etc`, its logs in `/var/log`."

## One tree, starting at /

Everything starts at the **root directory**, written `/`. There are no drive letters: other disks and USB sticks appear as directories somewhere inside the tree (see "Mounting" below).

```bash
ls /
```

## The important directories

| Directory | Contains | Example |
| --- | --- | --- |
| `/home` | Users' personal directories | `/home/anna` |
| `/root` | The root (administrator) user's home | |
| `/etc` | System-wide **configuration** files (plain text) | `/etc/hostname`, `/etc/ssh/sshd_config` |
| `/var` | Data that changes: logs, caches, databases, mail | `/var/log/syslog` |
| `/usr` | Installed programs and their files (read-only in normal use) | `/usr/bin/python3`, `/usr/share/doc` |
| `/bin`, `/sbin` | Essential commands; on modern distributions they're links to `/usr/bin` and `/usr/sbin` | `/bin/ls` |
| `/tmp` | Temporary files, often deleted at reboot | |
| `/opt` | Optional, self-contained software from other vendors | `/opt/google/chrome` |
| `/dev` | **Device files** representing hardware | `/dev/sda` (a disk), `/dev/null` |
| `/proc`, `/sys` | Virtual files with live information from the kernel | `/proc/cpuinfo` |
| `/boot` | The kernel and files needed to start the system | |
| `/mnt`, `/media` | Places to attach other filesystems (USB drives appear in `/media`) | |

> [!TIP]
> Three directories cover most of an administrator's day: **`/etc`** to configure, **`/var/log`** to read logs, and **`/home`** for users' files.

## "Everything is a file"

Linux represents many things as files, so the same tools work on all of them:

```bash
cat /proc/cpuinfo | head -5
cat /proc/uptime
ls -l /dev/null
```

- `/proc/cpuinfo` isn't stored on disk: the kernel generates it when you read it.
- `/dev/null` is a "black hole": anything written to it disappears. You'll use it in module 5 to discard output.
- Disks are files like `/dev/sda` or `/dev/nvme0n1`, which is why disk tools take file names as arguments.

## Mounting

Attaching a filesystem (a partition, a USB stick, a network share) to a directory in the tree is called **mounting**. The directory is the **mount point**:

```bash
df -h
```

`df -h` lists mounted filesystems, their size and free space, and where each is mounted. On WSL, your Windows drives appear under `/mnt`, for example `C:` as `/mnt/c`.

## Hidden files and your home

In your home directory, programs keep personal settings in **hidden** files and folders whose names start with a dot, such as `.bashrc` (Bash's settings) and `.ssh` (your SSH keys). `ls -a` shows them.

## Example: finding things on a server

You're asked, "Why did the web server stop last night, and which port is it set to?"

- Configuration → look in `/etc`, for example `/etc/nginx/`.
- Logs → look in `/var/log`, for example `/var/log/nginx/error.log`.
- The program itself → `/usr/sbin/nginx`.

You'll know where to look before you know anything about that particular web server.

## Try it

1. Run `ls /` and match each directory to the table.
2. Look at `/etc/hostname` and `/etc/os-release` with `cat`.
3. List `/var/log`. Which log files are there?
4. Run `df -h`. How much space is free on `/`?

## Summary

- Linux has one directory tree starting at `/`; other disks are mounted into it.
- `/etc` holds configuration, `/var` changing data and logs, `/usr` installed software, `/home` users' files.
- `/dev` holds device files; `/proc` and `/sys` show live kernel information.
- "Everything is a file," so the same tools work on files, devices and system information.
- Personal settings are hidden "dot files" in your home directory.

## Key terms

- **Root directory:** The top of the filesystem tree, `/`.
- **FHS:** The Filesystem Hierarchy Standard, which defines Linux's directory layout.
- **/etc:** The directory for system-wide configuration files.
- **/var/log:** The directory where logs are kept.
- **Mount point:** The directory where a filesystem is attached.
- **Dot file:** A hidden file whose name starts with a dot.
