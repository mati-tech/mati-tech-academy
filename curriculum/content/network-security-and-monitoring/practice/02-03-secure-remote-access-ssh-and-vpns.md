---
title: Harden SSH access to a server
kind: homework
submit: text
points: 15
minutes: 60
---

## Task

On your lab server:

1. Create an ed25519 key pair with a passphrase on your computer and install the public key for a non-root user on the server.
2. Configure the SSH server: no root login, no password or keyboard-interactive login, only your user allowed, `MaxAuthTries 3`. Test with `sshd -t` before reloading, and keep a session open while testing.
3. Prove that: key login works; password login is refused; root login is refused.
4. Restrict port 22 in your host firewall to one source address or subnet.
5. Make a few failed login attempts from another machine and find them in the logs. Show the lines and explain what they record.
6. Optional: set up a WireGuard tunnel between two lab machines and allow SSH only through the tunnel address range.

## What to hand in

Your `sshd_config` changes, the commands and outputs proving step 3, the firewall rule, the log lines from step 5 with your explanation, and (optionally) your WireGuard configs **with private keys removed**.

## How it's graded

| Criterion | Points |
| --- | --- |
| Key-based login set up correctly | 3 |
| Hardened configuration, tested safely | 4 |
| Proof that password and root logins fail | 3 |
| Firewall restriction on port 22 | 2 |
| Log evidence found and explained | 3 |
