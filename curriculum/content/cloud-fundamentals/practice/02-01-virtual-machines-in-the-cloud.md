---
title: Launch, configure and clean up a web server
kind: homework
submit: text
points: 20
minutes: 90
---

## Task

Use a free tier or trial credits, and **set a budget alert first**.

1. Launch a small Linux VM in a region near you, with:
   - a security group allowing HTTP from anywhere and SSH only from your IP (or no SSH, using a session manager instead),
   - a user-data script that installs a web server and writes a page containing the instance's host name and the date.
2. Show the page in your browser and connect to the VM. Run `uptime`, `df -h` and `sudo ss -tulpn`, and explain what each shows.
3. Stop and start the VM. Did its public IP change? What happened to your page?
4. Create a snapshot of its disk, then terminate the VM. Show that the instance and its root volume are gone, then delete the snapshot.
5. List every resource you created and confirm each is deleted (instance, volume, snapshot, security group, key pair, public IP).

## What to hand in

Your user-data script, screenshots or command output for each step, your explanations, and the clean-up list. **Remove your account ID, IPs and key contents** from screenshots.

## How it's graded

| Criterion | Points |
| --- | --- |
| Budget alert and correctly restricted security group | 4 |
| Working user-data configuration | 5 |
| Connection and correct explanations of the commands | 3 |
| Stop/start behaviour explained | 3 |
| Snapshot, termination and complete clean-up | 5 |
