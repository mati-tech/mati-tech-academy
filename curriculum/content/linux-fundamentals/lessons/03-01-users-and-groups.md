---
title: Users and groups
module: 3
position: 1
minutes: 25
objectives:
  - Explain why Linux has users and groups
  - Inspect users and groups with id, whoami, groups and /etc/passwd
  - Create a user, set a password and add the user to a group
skills: [linux-users-permissions]
sources:
  - title: "man7.org: useradd(8)"
    url: https://man7.org/linux/man-pages/man8/useradd.8.html
  - title: "man7.org: passwd(5), the password file"
    url: https://man7.org/linux/man-pages/man5/passwd.5.html
  - title: "man7.org: usermod(8)"
    url: https://man7.org/linux/man-pages/man8/usermod.8.html
---

## Why this matters

Linux was designed from the start for many people and programs sharing one machine. **Users** and **groups** decide who owns each file and who may read, change or run it. On a server, every person gets their own account, and every service (the web server, the database) runs as its own limited user, so a compromised program can't touch everything.

## Users

Every process and every file belongs to a **user**. Each user has a name and a number, the **UID** (user ID). There are three kinds:

| Kind | UID | Examples |
| --- | --- | --- |
| **root** | 0 | The administrator, who can do anything |
| **System users** | Usually below 1000 | `www-data` (web server), `syslog`; they run services and can't log in |
| **Normal users** | Usually 1000 and above | `anna`, `ivan` |

## Groups

A **group** is a set of users, used to give several people the same access: for example everyone in the group `developers` may edit `/srv/project`. Each user has one **primary group** (on Ubuntu, a group with the same name as the user) and may belong to more **supplementary groups**.

On Ubuntu, members of the group **`sudo`** may run administrative commands (lesson 3).

## Who am I?

```bash
whoami
id
groups
```

`id` shows everything at once, for example:

```text
uid=1000(anna) gid=1000(anna) groups=1000(anna),27(sudo),100(users)
```

## Where accounts are stored

Accounts are listed in plain-text files in `/etc`:

```bash
tail -3 /etc/passwd
grep "^root:" /etc/passwd
```

Each line of **`/etc/passwd`** describes one user, with fields separated by colons:

```text
anna:x:1000:1000:Anna Petrova:/home/anna:/bin/bash
```

| Field | Value |
| --- | --- |
| Name | `anna` |
| Password | `x` means the password is stored elsewhere (below) |
| UID / GID | `1000` / `1000` |
| Comment | Full name |
| Home directory | `/home/anna` |
| Shell | `/bin/bash` (system users have `/usr/sbin/nologin`, so they can't log in) |

Groups are listed in **`/etc/group`**. Passwords are stored as one-way **hashes** in **`/etc/shadow`**, which only root can read.

## Creating and managing users

These commands change the system, so they need administrator rights (`sudo`, lesson 3):

```bash
sudo adduser ivan
sudo usermod -aG developers ivan
groups ivan
sudo passwd ivan
sudo deluser ivan
```

| Command | Does |
| --- | --- |
| `sudo adduser ivan` | Ubuntu/Debian's friendly tool: creates the user, the home directory and the group, and asks for a password |
| `sudo useradd -m -s /bin/bash ivan` | The low-level tool, on every distribution (`-m` creates the home directory, `-s` sets the shell) |
| `sudo passwd ivan` | Set or change a user's password (`passwd` alone changes your own) |
| `sudo groupadd developers` | Create a group |
| `sudo usermod -aG developers ivan` | **A**dd ivan to the supplementary **G**roup developers |
| `sudo deluser ivan` (or `userdel`) | Delete the user (add `--remove-home` to delete their files too) |

> [!WARNING]
> Always use `usermod -aG` with **both** letters. Without `-a`, `-G` **replaces** all of the user's supplementary groups with the one you named, which can remove them from `sudo` and lock them out of administration.

A user's new group membership takes effect at their **next login**.

## Example: a team project

Two developers need to share a project folder:

```bash
sudo groupadd developers
sudo usermod -aG developers anna
sudo usermod -aG developers ivan
getent group developers
```

`getent group developers` shows the group and its members, for example `developers:x:1001:anna,ivan`. In the next lesson you'll give that group access to a folder.

## Try it

1. Run `id`. What is your UID, and which groups are you in? Are you in `sudo`?
2. Find your own line in `/etc/passwd` with `grep`. Which shell do you use?
3. On your practice system, create a user `student`, create a group `class`, add `student` to it, and check with `id student`.

## Summary

- Every process and file belongs to a user (UID) and a group (GID); root has UID 0.
- System users run services and can't log in; normal users start at UID 1000 on most systems.
- `whoami`, `id` and `groups` show your identity; `/etc/passwd`, `/etc/group` and `/etc/shadow` store accounts.
- `adduser`/`useradd`, `passwd`, `groupadd`, `usermod -aG` and `deluser` manage accounts (with sudo).
- Always use `-aG` when adding a user to a group.

## Key terms

- **User:** An account that owns files and runs processes.
- **UID:** The number that identifies a user; root is 0.
- **Group:** A set of users that share permissions.
- **Primary group:** The group a user's new files belong to by default.
- **/etc/passwd:** The file listing user accounts.
- **/etc/shadow:** The root-only file holding password hashes.
