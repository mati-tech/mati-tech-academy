---
title: Install, run and monitor a web server
kind: lab
submit: text
points: 15
minutes: 45
---

## Task

Use a virtual machine, a cloud server or a Linux computer with systemd (or WSL with systemd turned on). Paste your commands and output.

1. Update the package lists and upgrade the system.
2. Install the `nginx` web server.
3. Check its service status. Is it running? Is it enabled at boot?
4. Open `http://localhost` in a browser on the machine, or run `curl -s http://localhost | head -5`, to see the default page.
5. Stop nginx, check its status, and show that the page no longer loads. Start it again.
6. Disable it at boot, check with `systemctl is-enabled nginx`, then enable it again.
7. Find nginx's processes with `pgrep -a nginx` and its memory use in `top` or `ps aux`.
8. Show the last 20 lines of its journal, and find its access log in `/var/log/nginx/`. Which requests from step 4 appear in it?
9. Remove nginx with `apt purge` and clean up with `autoremove`.

## What to hand in

Your commands and output for every step, with a sentence explaining each result.

## How it's graded

| Criterion | Points |
| --- | --- |
| System updated, nginx installed | 2 |
| Status read and explained (running, enabled) | 3 |
| Stop, start, disable and enable shown | 3 |
| Processes and memory found | 2 |
| Journal and access log read; requests identified | 3 |
| Clean removal | 2 |
