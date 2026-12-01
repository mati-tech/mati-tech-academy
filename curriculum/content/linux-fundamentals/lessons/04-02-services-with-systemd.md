---
title: Services with systemd
module: 4
position: 2
minutes: 25
objectives:
  - Explain what services and systemd are
  - Start, stop, restart and check services with systemctl
  - Enable services to start at boot
  - Read service logs with journalctl
skills: [linux-processes-services]
sources:
  - title: "systemd: systemctl manual"
    url: https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
  - title: "systemd: journalctl manual"
    url: https://www.freedesktop.org/software/systemd/man/latest/journalctl.html
---

## Why this matters

On a server, the important programs (the web server, the database, SSH) run all the time in the background, start automatically when the machine boots, and restart if they crash. These are **services**, and on almost every modern distribution they're managed by **systemd**. "Is it running? Restart it. Why did it fail?" are questions you'll answer with `systemctl` and `journalctl` every week.

## Services and systemd

A **service** (also called a **daemon**) is a program that runs in the background without a terminal, usually waiting for requests: `ssh` waits for logins, `nginx` waits for web requests.

**systemd** is the first process the kernel starts (PID 1). It starts all the other services in the right order at boot, watches them, and restarts them according to their configuration. Each service is described by a **unit** file, such as `ssh.service`.

## systemctl: controlling services

```bash
systemctl status ssh
sudo systemctl start nginx
sudo systemctl stop nginx
sudo systemctl restart nginx
sudo systemctl reload nginx
```

| Command | Does |
| --- | --- |
| `systemctl status name` | Is it running? Since when? Its PID, memory, and its last log lines |
| `sudo systemctl start name` | Start it now |
| `sudo systemctl stop name` | Stop it now |
| `sudo systemctl restart name` | Stop and start it, for example after a configuration change |
| `sudo systemctl reload name` | Re-read its configuration without stopping (if the service supports it) |

You can leave out `.service`: `ssh` means `ssh.service`.

### Reading status

```text
● nginx.service - A high performance web server and a reverse proxy server
     Loaded: loaded (/usr/lib/systemd/system/nginx.service; enabled; preset: enabled)
     Active: active (running) since Mon 2026-11-30 09:12:01 MSK; 2h ago
   Main PID: 812 (nginx)
```

- **Loaded … enabled:** the unit file was found and the service starts at boot.
- **Active: active (running):** it's running now. Other states: `inactive (dead)` (stopped) and `failed` (it crashed or couldn't start).
- The last lines of its log follow below.

## Starting at boot: enable and disable

Starting a service and making it start at **boot** are separate:

```bash
sudo systemctl enable nginx
sudo systemctl disable nginx
sudo systemctl enable --now nginx
systemctl is-enabled nginx
systemctl is-active nginx
```

- `enable` makes it start at every boot; `disable` stops that.
- `enable --now` enables it **and** starts it immediately.
- `is-active` and `is-enabled` print one word, handy in scripts.

```bash
systemctl list-units --type=service --state=running
systemctl --failed
```

The first lists running services; the second lists failed units, a good first check on a misbehaving server.

## Logs: journalctl

systemd collects the output of services in the **journal**:

```bash
journalctl -u nginx
journalctl -u nginx --since "1 hour ago"
journalctl -u nginx -f
journalctl -p err -b
```

| Option | Shows |
| --- | --- |
| `-u name` | One service's logs |
| `--since "1 hour ago"` / `--since today` | Recent entries only |
| `-f` | Follow new entries live (like `tail -f`) |
| `-n 50` | The last 50 lines |
| `-p err` | Only errors and worse |
| `-b` | Since the last boot |

Many programs also write their own log files in `/var/log` (for example `/var/log/nginx/error.log`), so check both.

## Example: the website is down

```bash
systemctl status nginx
journalctl -u nginx -n 20
sudo nginx -t
sudo systemctl restart nginx
systemctl is-active nginx
```

1. Status shows `failed`.
2. The journal says there's a syntax error in a configuration file, on a specific line.
3. After fixing the line, `nginx -t` (nginx's own configuration test) says the syntax is OK.
4. Restart, and check that it's active again.

> [!NOTE]
> WSL and many containers don't run systemd by default, so `systemctl` may report that the system wasn't booted with systemd. On recent WSL versions you can turn systemd on (see Microsoft's WSL documentation); a virtual machine or cloud server always has it.

## Try it

On a system with systemd:

1. Check the status of the `ssh` (or `cron`) service. Is it enabled? Since when is it running?
2. List all running services, and check whether any units have failed.
3. Show the last 20 log lines of one service, and all errors since the last boot.

## Summary

- Services (daemons) run in the background; systemd (PID 1) starts and supervises them using unit files.
- `systemctl status/start/stop/restart/reload name` controls a service now.
- `systemctl enable/disable` controls starting at boot; `enable --now` does both.
- `systemctl --failed` finds broken services.
- `journalctl -u name` shows a service's logs; add `-f`, `--since`, `-n`, `-p err` or `-b`.

## Key terms

- **Service (daemon):** A program that runs in the background, usually waiting for requests.
- **systemd:** The system and service manager on most Linux distributions, running as PID 1.
- **Unit:** A systemd configuration item, such as a service.
- **Enabled:** Configured to start automatically at boot.
- **Journal:** systemd's log store, read with journalctl.
