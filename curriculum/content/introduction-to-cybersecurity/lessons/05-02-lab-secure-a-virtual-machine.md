---
title: "Lab: secure a virtual machine"
module: 5
position: 2
minutes: 75
objectives:
  - Record a security baseline of a Linux server
  - Apply updates, account, SSH, firewall and service hardening
  - Add automatic protection against brute-force logins
  - Verify the result from outside with a port scan and from inside with an audit tool
skills: [system-network-defense, incident-response]
sources:
  - title: "Ubuntu Server documentation: OpenSSH server"
    url: https://ubuntu.com/server/docs/how-to/security/openssh-server/
  - title: "OpenBSD manual: sshd_config(5)"
    url: https://man.openbsd.org/sshd_config
  - title: "Ubuntu Server documentation: Firewall (ufw)"
    url: https://ubuntu.com/server/docs/how-to/security/firewalls/
  - title: "Nmap Reference Guide"
    url: https://nmap.org/book/man.html
  - title: "Lynis (CISOfy) documentation"
    url: https://cisofy.com/documentation/lynis/
---

## Why this matters

This lab puts modules 1–3 into practice on a real system, in the same order a professional uses: measure, harden, verify, document. You'll finish with a server that resists the automated attacks every internet-facing machine receives, and with a before-and-after report that shows exactly what you changed and why.

> [!WARNING]
> Use a virtual machine **you own**: an Ubuntu Server VM in VirtualBox, UTM or Hyper-V, or a small cloud server of your own. Scan only that VM. Before starting, take a **snapshot** of the VM so you can roll back if you lock yourself out.

You need: the VM (with `openssh-server` installed), its IP address (`ip a` on the VM), and a second machine (your own computer) to connect from. Keep a text file open as your **lab report**, and paste commands and results into it as you go.

## Step 1: Baseline (10 minutes)

Record the state **before** you change anything:

```bash
lsb_release -a
apt list --upgradable 2>/dev/null | wc -l
sudo ss -tulpn
systemctl list-units --type=service --state=running --no-pager
getent passwd | awk -F: '$3 >= 1000 && $3 < 65534 {print $1}'
getent group sudo
sudo sshd -T | grep -Ei '^(passwordauthentication|permitrootlogin|pubkeyauthentication)'
sudo ufw status
```

These show: the release; how many updates are waiting; what's listening on the network; running services; normal user accounts; who has sudo rights; the **effective** SSH settings; and whether the firewall is on.

From your **own computer**, scan the VM to see it as an attacker would (install Nmap from nmap.org or your package manager):

```bash
nmap -sV 192.168.56.10
```

Replace the address with your VM's. `-sV` asks Nmap to identify the software behind each open port. Save the output in your report.

## Step 2: Update (10 minutes)

```bash
sudo apt update
sudo apt full-upgrade -y
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

Answer **Yes** to automatic security updates. If the upgrade installed a new kernel, reboot (`sudo reboot`) and reconnect.

## Step 3: Accounts (10 minutes)

- Work as a **normal user** with sudo, never as root. If you've been logging in as root, create a user first: `sudo adduser anna` and `sudo usermod -aG sudo anna`.
- **Lock** accounts nobody uses: `sudo passwd -l olduser` (unlock with `-u`).
- Check that only the right people are in the `sudo` group: `getent group sudo`.

## Step 4: SSH with keys only (15 minutes)

On your **own computer**, create a key and copy it to the VM if you haven't already (Linux course, lesson 5.3):

```bash
ssh-keygen -t ed25519
ssh-copy-id anna@192.168.56.10
ssh anna@192.168.56.10
```

The last command must log you in **without** your account password. Keep this session open. On the VM, create a hardening file:

```bash
sudo nano /etc/ssh/sshd_config.d/00-hardening.conf
```

with these lines:

```text
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
MaxAuthTries 3
```

Why `00-` at the start of the name? For most settings, `sshd` uses the **first** value it reads, and it reads the files in `sshd_config.d` in alphabetical order. Some images (cloud images in particular) include a file like `50-cloud-init.conf` that switches password login back on; a name starting with `00-` makes sure yours is read first. Then test, apply and check the **effective** settings:

```bash
sudo sshd -t
sudo systemctl restart ssh
sudo sshd -T | grep -Ei '^(passwordauthentication|kbdinteractiveauthentication|permitrootlogin|maxauthtries)'
```

Now open a **new** terminal on your computer and confirm you can still log in with your key. Then try a password login to prove it's refused:

```bash
ssh -o PubkeyAuthentication=no anna@192.168.56.10
```

It should answer `Permission denied (publickey)`.

## Step 5: Firewall (10 minutes)

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw limit OpenSSH
sudo ufw enable
sudo ufw status verbose
```

`limit` allows SSH but temporarily blocks an address that opens connections too quickly. Allow other ports only for services this server really offers (for example `sudo ufw allow 443/tcp` for a web server).

## Step 6: Remove what isn't needed, add brute-force protection (10 minutes)

Look at your baseline list of services and listening ports. For each one, decide: needed or not? Stop and disable what isn't, for example:

```bash
sudo systemctl disable --now cups
```

(Only disable services you've identified; `cups` is the printing service and is often present on desktop installs.) Then install **fail2ban**, which watches the SSH log and blocks addresses with repeated failures; on Ubuntu, its SSH protection is enabled when installed:

```bash
sudo apt install -y fail2ban
sudo fail2ban-client status sshd
```

## Step 7: Verify (10 minutes)

From your own computer, scan again and compare with step 1:

```bash
nmap -sV 192.168.56.10
```

On the VM, run an audit with **Lynis**, a free open-source auditing tool that checks hundreds of settings and gives a "hardening index" with suggestions:

```bash
sudo apt install -y lynis
sudo lynis audit system
```

Read its **Warnings** and **Suggestions**. Pick two you understand and apply them, or explain in your report why you won't.

Finally, check the logs show what you expect: your key logins, and the refused password attempt from step 4:

```bash
journalctl -u ssh --since "1 hour ago" --no-pager | tail -n 20
```

## Step 8: Report

Finish your lab report with a before-and-after table:

| Item | Before | After |
| --- | --- | --- |
| Updates waiting | | |
| Open ports (Nmap) | | |
| Password login over SSH | | |
| Root login over SSH | | |
| Firewall | | |
| Brute-force protection | | |
| Lynis hardening index | (first run) | (after your fixes) |

And three sentences: which change reduces the most risk, and why?

## Summary

- Measure first: versions, updates, ports, services, accounts, effective SSH settings, firewall, and an outside scan.
- Harden: updates (automatic), least-privilege accounts, SSH keys only with no root login, default-deny firewall, fewer services, fail2ban.
- In `sshd_config.d`, the first value read wins: name your file so it's read first, and check with `sshd -T`.
- Verify from outside (Nmap) and inside (Lynis, logs), and document before and after.

## Key terms

- **Baseline:** A record of a system's state before changes, used for comparison.
- **Port scan:** Checking which network ports on a host accept connections.
- **Nmap:** A widely used open-source network scanner.
- **fail2ban:** A tool that bans addresses showing repeated failed logins.
- **Lynis:** An open-source security auditing tool for Linux and Unix systems.
