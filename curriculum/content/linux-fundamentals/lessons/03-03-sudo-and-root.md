---
title: sudo and root
module: 3
position: 3
minutes: 20
objectives:
  - Explain what root can do and why you shouldn't work as root
  - Run individual administrative commands with sudo
  - Check sudo rights and read the authentication log
skills: [linux-users-permissions]
sources:
  - title: "Sudo project: sudo manual"
    url: https://www.sudo.ws/docs/man/sudo.man/
  - title: "man7.org: su(1)"
    url: https://man7.org/linux/man-pages/man1/su.1.html
---

## Why this matters

Installing software, creating users, changing system settings and reading some logs require administrator rights. On Linux, the administrator is **root**, and root can do **anything**, including deleting the whole system with one typo. **sudo** lets you use root's power one command at a time, deliberately, with a record of what was done. It's how every Linux server is administered.

## root

The **root** user (UID 0) ignores file permissions completely and can change everything. That's necessary for administration and dangerous for everyday work: a mistyped `rm` as root has no safety net, and any program you run as root can do anything to the system.

The rule: **work as a normal user and use administrator rights only for the commands that need them.**

## sudo

`sudo` ("superuser do") runs **one** command as root:

```bash
sudo apt update
sudo nano /etc/hosts
sudo systemctl restart ssh
```

- The first time (and again after about 15 minutes of not using it, by default), sudo asks for **your own** password, not root's.
- Only users allowed by the sudo configuration can use it. On Ubuntu, those are members of the group `sudo`; on Fedora and RHEL-based systems, the group `wheel`.
- Every use is **logged**, so administrators can see who did what.

If you're not allowed, you'll see a message like "anna is not in the sudoers file". An administrator must add you to the right group.

```bash
sudo -l
sudo -v
```

`sudo -l` lists what you're allowed to run; `sudo -v` refreshes your sudo timestamp without running anything.

### A common surprise: redirection

```bash
sudo echo "127.0.0.1 test.local" >> /etc/hosts
```

This fails with "Permission denied", because the `>>` redirection is done by **your** shell, not by the root process. Use `tee`, which runs as root and writes the file:

```bash
echo "127.0.0.1 test.local" | sudo tee -a /etc/hosts
```

(Pipes and redirection are explained in module 5.)

## Becoming root (and why to avoid it)

```bash
sudo -i
```

`sudo -i` opens a **root shell**: the prompt changes to end with `#`, and every command runs as root until you type `exit`. It's occasionally convenient for a long series of administrative tasks, but it removes the "pause and think" that typing `sudo` gives you. On Ubuntu, the root account has no password by default, so `su -` (switch to root) doesn't work there; use `sudo`.

## Editing system files safely

- Copy the file first: `sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak`.
- Edit with `sudo nano /path/file`.
- Many services can check their configuration before you restart them (for example `sudo sshd -t` for SSH); use it, because a broken configuration can lock you out of a remote server.
- Never edit `/etc/sudoers` directly: use `sudo visudo`, which checks the file before saving. A broken sudoers file can remove everyone's administrator access.

## Who used sudo?

On Ubuntu, sudo usage and logins are recorded in `/var/log/auth.log`:

```bash
sudo grep sudo /var/log/auth.log | tail -5
```

On systems that use only the systemd journal: `sudo journalctl _COMM=sudo | tail`.

> [!WARNING]
> Be very suspicious of instructions that tell you to run something with sudo that you don't understand, especially `curl … | sudo bash`, which downloads a script and runs it with full control of your system. Read the script first, and use your distribution's packages when possible.

## Try it

1. Run `sudo -l` to see your rights.
2. Try `cat /etc/shadow` without sudo, then with sudo. What's the difference, and why?
3. Make a backup copy of `/etc/hosts` in your home directory, then add a test line to the real file with `tee -a`. Check it with `tail -2 /etc/hosts`, then restore the original with `sudo cp`.

## Summary

- root (UID 0) can do anything; work as a normal user.
- `sudo command` runs one command as root after asking for your own password; it's logged.
- Members of `sudo` (Ubuntu) or `wheel` (Fedora, RHEL) may use sudo.
- Redirection runs in your own shell: use `| sudo tee` to write root-owned files.
- Back up before editing system files, test configurations, use `visudo` for sudoers, and never run scripts you don't understand as root.

## Key terms

- **root:** The administrator account, UID 0, with unlimited rights.
- **sudo:** A command that runs another command with root rights.
- **sudoers:** The configuration that says who may use sudo; edit it with visudo.
- **Root shell:** A shell running as root, shown by a `#` prompt.
- **tee:** A command that writes its input to a file and to the screen.
