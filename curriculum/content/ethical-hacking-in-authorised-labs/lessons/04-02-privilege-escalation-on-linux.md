---
title: Privilege escalation on Linux
module: 4
position: 2
minutes: 40
objectives:
  - Enumerate a Linux host for weaknesses
  - Explain common escalation paths
  - Recommend hardening
skills: [pentest-discovery-exploitation]
sources:
  - title: "GTFOBins: Unix binaries that can be abused"
    url: https://gtfobins.github.io/
  - title: "MITRE ATT&CK: Privilege escalation tactic"
    url: https://attack.mitre.org/tactics/TA0004/
  - title: "CIS Benchmarks for Linux"
    url: https://www.cisecurity.org/cis-benchmarks
---

## Why this matters

An initial foothold usually gives a low-privileged account: the web server's `www-data`, a developer's SSH login. Real damage (reading every database, installing persistence, pivoting) needs **root**. Privilege escalation is often possible not through exotic exploits but through ordinary misconfigurations: a script run by root that anyone can edit, an over-generous `sudo` rule, a program with the SUID bit that can spawn a shell. Finding these, and explaining how to remove them, is a core part of internal tests.

## Common escalation paths

| Weakness | Example | Fix |
|---|---|---|
| **sudo misconfiguration** | `user ALL=(root) NOPASSWD: /usr/bin/vim` (vim can run a shell) | Least privilege; avoid editors, interpreters and pagers in sudo rules |
| **SUID/SGID binaries** | A copy of `find` or `python3` with SUID root | Remove unnecessary SUID bits; audit regularly |
| **Writable files run by root** | World-writable cron script or systemd unit | Correct ownership and permissions |
| **Credentials in files** | Database passwords in config files, history, backups | Secret management, permissions |
| **Kernel and software vulnerabilities** | Unpatched local privilege escalation CVEs (for example PwnKit, CVE-2021-4034, in polkit's pkexec) | Patching |
| **Capabilities and groups** | `cap_setuid` on an interpreter; membership of the `docker` or `disk` group | Remove; treat these groups as root-equivalent |

GTFOBins documents how common programs can be abused when given extra privileges; enumeration scripts such as LinPEAS and `linux-smart-enumeration` check hundreds of these automatically.

## Enumerating a lab filesystem

The example builds a small lab filesystem tree in a temporary folder, with the kinds of weaknesses found on real servers, and runs a minimal enumeration that checks permissions, SUID bits, sudo rules and stored secrets:

```python
import os, stat, tempfile, re
root = tempfile.mkdtemp()
def make(path, content="", mode=0o644):
    p = os.path.join(root, path.lstrip("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(content); os.chmod(p, mode); return p
make("/etc/crontab", "*/5 * * * * root /opt/backup/run.sh\n17 * * * * root run-parts /etc/cron.hourly\n")
make("/opt/backup/run.sh", "#!/bin/sh\ntar czf /var/backups/www.tgz /var/www\n", 0o777)      # world-writable, run by root
make("/etc/sudoers.d/deploy", "deploy ALL=(root) NOPASSWD: /usr/bin/vim /etc/nginx/nginx.conf\nana ALL=(root) /usr/bin/systemctl restart nginx\n", 0o440)
make("/usr/local/bin/find", "binary", 0o4755)                                                   # SUID copy of find
make("/usr/bin/passwd", "binary", 0o4755)                                                       # normal SUID program
make("/var/www/app/.env", "DB_USER=app\nDB_PASSWORD=Pr0d-db-2026\n", 0o644)
SHELL_ESCAPES = {"vim", "find", "less", "python3", "bash", "awk", "tar"}                         # a few GTFOBins entries
EXPECTED_SUID = {"passwd", "sudo", "su", "mount", "umount", "ping"}
for dirpath, _, files in os.walk(root):
    for f in files:
        p = os.path.join(dirpath, f); m = os.stat(p).st_mode; rel = p[len(root):]
        if m & stat.S_ISUID and f not in EXPECTED_SUID:
            print(f"[SUID]      {rel}: unexpected SUID binary" + (" (GTFOBins shell escape)" if f in SHELL_ESCAPES else ""))
        if m & stat.S_IWOTH: print(f"[WRITABLE]  {rel}: world-writable")
cron = open(os.path.join(root, "etc/crontab")).read()
for script in re.findall(r"root (/\S+)", cron):
    sp = os.path.join(root, script.lstrip("/"))
    if os.path.exists(sp) and os.stat(sp).st_mode & stat.S_IWOTH:
        print(f"[CRON]      {script} runs as root every 5 minutes and anyone can edit it -> root")
for line in open(os.path.join(root, "etc/sudoers.d/deploy")):
    user, nopw, cmd = re.match(r"(\S+) \S+=\(root\) (NOPASSWD: )?(\S+)", line).groups()
    if os.path.basename(cmd) in SHELL_ESCAPES:
        print(f"[SUDO]      {user} may run {cmd} as root{' without password' if nopw else ''}: shell escape -> root")
for dirpath, _, files in os.walk(root):
    for f in files:
        text = open(os.path.join(dirpath, f), errors="ignore").read()
        for k in re.findall(r"(\w*PASSWORD\w*)=", text): print(f"[SECRET]    {os.path.join(dirpath, f)[len(root):]}: contains {k} (world-readable)")
```

```text
[SUID]      /usr/local/bin/find: unexpected SUID binary (GTFOBins shell escape)
[WRITABLE]  /opt/backup/run.sh: world-writable
[CRON]      /opt/backup/run.sh runs as root every 5 minutes and anyone can edit it -> root
[SUDO]      deploy may run /usr/bin/vim as root without password: shell escape -> root
[SECRET]    /var/www/app/.env: contains DB_PASSWORD (world-readable)
```

Four separate paths to root or sensitive data, none needing an exploit: a world-writable script run by root's cron, a sudo rule allowing `vim` (which can open a shell), an unexpected SUID copy of `find`, and a world-readable `.env` with the production database password. The normal SUID `passwd` wasn't flagged. In a real test, you'd demonstrate one path safely (for example create a marker file as root in `/tmp`, with permission) and report all of them.

## Recommending hardening

- Patch regularly, including the kernel and polkit/sudo.
- Least-privilege sudo rules naming exact commands with fixed arguments; never interpreters, editors or pagers.
- Audit SUID/SGID files and capabilities against a baseline (`find / -perm -4000`).
- Correct permissions on scripts and directories used by root; check with CIS benchmarks or Lynis.
- Keep secrets out of world-readable files; use secret managers.
- Treat `docker`, `lxd` and `disk` group membership as root.

## Common mistakes

- **Jumping to kernel exploits** (risky, may crash the host) before checking misconfigurations.
- **Running enumeration scripts** that change the system or aren't understood.
- **Leaving changes behind** (modified scripts, new files) after the test.
- **Reporting only the path used**, not all paths found.
- **Ignoring containers**: root in a container with a mounted Docker socket is root on the host.

## Try it

You have a shell as `www-data`. `sudo -l` shows `(root) NOPASSWD: /usr/bin/tar`. Explain the risk and the fix without writing an exploit.

Possible answer: tar can run external commands (options such as `--checkpoint-action` execute a program), so being able to run tar as root without a password means running any command as root: full compromise from the web server account. Fix: remove the rule; if backups need root, run a fixed root-owned backup script via sudo (with no user-controlled arguments) or a systemd timer, and never grant sudo to the web server account.

## Summary

- Linux privilege escalation usually exploits misconfigurations: sudo rules, SUID binaries, writable root-run files, exposed secrets, dangerous groups, unpatched software.
- Enumerate methodically (manually and with tools like LinPEAS), using GTFOBins to understand abuse of common programs.
- Demonstrate safely, clean up, report every path and recommend patching, least privilege and permission audits.

## Key terms

- **Privilege escalation:** Gaining higher privileges than initially obtained.
- **SUID bit:** A permission that runs a program as its owner.
- **GTFOBins:** A catalogue of Unix programs abusable with extra privileges.
- **Enumeration:** Systematically collecting information about a system.
- **Capabilities:** Fine-grained Linux privileges that can be given to programs.
