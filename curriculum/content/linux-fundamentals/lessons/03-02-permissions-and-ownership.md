---
title: Permissions and ownership
module: 3
position: 2
minutes: 30
objectives:
  - Read the permission string in ls -l output
  - Explain read, write and execute for files and for directories
  - Change permissions with chmod, in symbolic and numeric form
  - Change the owner and group with chown and chgrp
skills: [linux-users-permissions]
sources:
  - title: "man7.org: chmod(1)"
    url: https://man7.org/linux/man-pages/man1/chmod.1.html
  - title: "man7.org: chown(1)"
    url: https://man7.org/linux/man-pages/man1/chown.1.html
  - title: "GNU Coreutils manual: File permissions"
    url: https://www.gnu.org/software/coreutils/manual/html_node/File-permissions.html
---

## Why this matters

"Permission denied" is one of the most common errors on Linux, and wrong permissions are a common security hole: a private key that everyone can read, a web folder anyone can write to. Understanding the permission system lets you fix the error properly instead of reaching for dangerous shortcuts.

## Reading permissions

```text
-rwxr-xr-- 1 anna developers 1234 Nov 30 18:05 deploy.sh
```

The first column has ten characters:

```text
-   rwx   r-x   r--
|    |     |     |
|  owner group others
type
```

- **Type:** `-` a regular file, `d` a directory, `l` a symbolic link.
- Then three sets of three: what the **owner** (`anna`) may do, what members of the **group** (`developers`) may do, and what **others** (everyone else) may do.
- Each set is **r** (read), **w** (write) and **x** (execute), or `-` where the permission is missing.

So `deploy.sh` can be read, changed and run by anna; read and run by developers; only read by everyone else.

## What r, w and x mean

| Permission | On a file | On a directory |
| --- | --- | --- |
| **r** read | See the contents | List the names inside (`ls`) |
| **w** write | Change the contents | Create, delete and rename files inside it |
| **x** execute | Run it as a program or script | Enter it (`cd`) and reach files inside it |

Note the directory rules: to delete a file, you need **write permission on the directory**, not on the file. And without `x` on a directory, you can't open anything in it, even files you have permission to read.

## chmod: changing permissions

Only the file's owner (or root) can change its permissions.

### Symbolic form

```bash
touch deploy.sh notes.txt
chmod u+x deploy.sh
chmod go-w notes.txt
chmod o-r notes.txt
chmod a+r notes.txt
chmod u=rw,g=r,o= notes.txt
ls -l deploy.sh notes.txt
```

- **Who:** `u` (user/owner), `g` (group), `o` (others), `a` (all).
- **Action:** `+` add, `-` remove, `=` set exactly.
- **What:** `r`, `w`, `x`.

### Numeric (octal) form

Each permission has a value: **r = 4, w = 2, x = 1**. Add them for each of owner, group and others:

| Digits | Permissions | Typical use |
| --- | --- | --- |
| `644` | `rw-r--r--` | Normal files: owner edits, everyone reads |
| `600` | `rw-------` | Private files (SSH private keys, passwords) |
| `755` | `rwxr-xr-x` | Programs, scripts and directories everyone may use |
| `700` | `rwx------` | Private directories and scripts |
| `664` / `775` | `rw-rw-r--` / `rwxrwxr-x` | Files / directories a group edits together |

```bash
touch secret.txt script.sh
chmod 600 secret.txt
chmod 755 script.sh
ls -l secret.txt script.sh
```

`chmod -R` changes a whole directory tree. Use it carefully, because files and directories usually need different permissions.

> [!WARNING]
> `chmod 777` (everyone may read, write and run) "fixes" permission errors by removing all protection. Never use it on a server. Find out **who** needs access and grant only that, usually through a group.

## chown and chgrp: changing ownership

Changing a file's owner requires root:

```bash
sudo chown ivan report.txt
sudo chown ivan:developers report.txt
sudo chgrp developers report.txt
sudo chown -R www-data:www-data /var/www/site
```

`chown user:group` sets both at once; `-R` applies it to everything inside a directory.

## Example: a shared team folder

The `developers` group from the last lesson needs a folder they can all edit, which other users can only read:

```bash
sudo mkdir -p /srv/project
sudo chgrp developers /srv/project
sudo chmod 2775 /srv/project
ls -ld /srv/project
```

- `chgrp developers` gives the folder to the group.
- `775` lets the owner and the group create and delete files, and others list and read.
- The leading `2` sets the **setgid** bit on the directory: new files created inside automatically belong to the `developers` group instead of each person's own group. `ls -ld` shows it as an `s` in the group's execute position: `drwxrwsr-x`.

## Try it

1. Create a script file, check its permissions, then make it executable for you only.
2. Write the numeric form of `rw-r-----` and `rwxr-x---`.
3. Create a private notes file that only you can read and write. Check with `ls -l`.

Answers for 2: `640` and `750`.

## Summary

- `ls -l` shows type, then owner, group and others' permissions: r, w, x.
- On directories, r lists, w creates and deletes inside, x enters.
- `chmod` changes permissions: symbolic (`u+x`, `go-w`) or numeric (`644`, `600`, `755`).
- `chown user:group` and `chgrp` change ownership (root only).
- Never use `777`; grant access to the right group instead.

## Key terms

- **Permission:** Read, write or execute rights for the owner, group or others.
- **Owner:** The user a file belongs to.
- **chmod:** The command that changes permissions.
- **Octal notation:** Writing permissions as digits, with r = 4, w = 2, x = 1.
- **chown:** The command that changes a file's owner and group.
- **setgid directory:** A directory whose new files inherit its group.
