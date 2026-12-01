---
title: "Capstone: set up, secure and automate a Linux server"
kind: capstone
submit: [file, text]
points: 100
minutes: 480
---

## The brief

A small studio wants a Linux machine to host its internal web page and keep nightly backups of its shared files. You'll set it up from a fresh install, secure it, automate the backups, and write a short handover document so someone else could run it.

Use an Ubuntu or Debian virtual machine (VirtualBox, UTM, Hyper-V), a cloud server or a spare computer. You need `sudo` on it and a second machine (your own computer is fine) to connect from over SSH.

## Your tasks

### 1. Users and files (15 points)

- Create two users, `alex` and `sam`, and a group `studio` that both belong to. Give `alex` sudo rights; `sam` gets none.
- Create `/srv/studio/shared` owned by group `studio`, so both users can create and edit files there and other users can't read it. Show the permissions with `ls -ld` and explain each part.
- Prove it: create a file as `sam`, edit it as `alex`, and show that a third user (or `nobody`) is refused.

### 2. Software and services (15 points)

- Update the system, install `nginx`, and replace its default page with a simple page for the studio.
- Show that the service is active and enabled at boot, and load the page with `curl` from the server and from your second machine.
- Find nginx's processes and its last 20 journal lines. Explain one line of its access log.

### 3. Secure remote access (20 points)

- Install `openssh-server`. From your second machine, create an Ed25519 key pair and log in to `alex` with the key.
- Add a `Host` entry in `~/.ssh/config` on your machine so `ssh studio` works.
- With key login confirmed in a second session, turn off password login and root login in a file under `/etc/ssh/sshd_config.d/`, check with `sudo sshd -t`, restart SSH, and show that a password login is now refused.
- Show the permissions of `~/.ssh` and `authorized_keys` on the server.

### 4. Automated backups (30 points)

- Adapt the backup script from the lab so it backs up `/srv/studio/shared` to `/var/backups/studio` (or another folder you justify), keeps 14 copies and logs every run.
- Add one improvement of your own, for example: skip and log an error when the disk is over 90% full, copy the newest archive to your second machine with `scp`, or back up the nginx site too.
- Test the normal path, the 14-copy limit (use a small keep value to test, then set 14) and the error path. Show the outputs and log lines.
- Schedule it nightly with cron (decide whose crontab, yours or root's, and explain why). Prove it ran with a temporary frequent schedule and the log.
- Do a restore test into a separate folder and prove the files match with `diff -r`.

### 5. Handover document (20 points)

Write 1–2 pages someone else could follow:

- what runs on the server, who the users are and what they can do;
- how to log in, and how to add a new person's SSH key;
- where backups go, when they run, how to check they worked, and step-by-step how to restore a file;
- three things you'd do next to make the server more secure or reliable, and why.

## What to hand in

One document (PDF or a shared link) with your commands, output or screenshots for every task, your final script, your crontab line, and the handover document.

## How it's graded

| Section | Points |
| --- | --- |
| 1. Users, group and shared folder with correct permissions, proven | 15 |
| 2. nginx installed, running, enabled, reachable; logs explained | 15 |
| 3. Key login, SSH config entry, password and root login disabled safely | 20 |
| 4. Working, tested, scheduled backup with an improvement and a restore test | 30 |
| 5. Clear handover document with next steps | 20 |
| **Total** | **100** |
