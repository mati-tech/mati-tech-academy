---
title: Investigate a server's logs
kind: lab
submit: [file, text]
points: 15
minutes: 60
---

## Task

You'll analyse SSH logs with a script and write a short report, as a junior SOC analyst would.

1. **Get logs.** Use your own Linux VM: turn on SSH password login **on the VM only, temporarily** and make some failed and successful logins from your own machine, with real and non-existent user names. Then export the log with `sudo cp /var/log/auth.log ~/auth-sample.log` (or `journalctl -u ssh > ~/auth-sample.log`). Turn password login off again afterwards. If you have no VM, write a realistic sample file of at least 30 lines yourself in the format shown in the lesson.
2. **Extend the script** from the lesson so that it reads a file given on the command line and reports:
   - failed logins per IP address and per user name, busiest first;
   - addresses with 5 or more failures (likely brute force);
   - successful logins that followed failures from the same address;
   - the first and last time each flagged address appears.
3. **Write a one-page incident note** for one flagged address: what happened, when, whether any login succeeded, how serious it is, and what you recommend (for example keys only, `ufw limit`, fail2ban).
4. **Privacy check:** list everything in your log file that is personal or sensitive, and how long you think such logs should be kept.

## What to hand in

Your script, its output on your log file, the incident note and your privacy answer.

## How it's graded

| Criterion | Points |
| --- | --- |
| Script reads a file and reports per IP and per user correctly | 4 |
| Brute-force and success-after-failure detection work | 4 |
| Time ranges for flagged addresses | 2 |
| Clear incident note with sensible recommendations | 4 |
| Thoughtful privacy answer | 1 |
