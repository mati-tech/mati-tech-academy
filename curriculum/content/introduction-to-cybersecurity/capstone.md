---
title: "Capstone: assess and secure a small system"
kind: capstone
submit: [file, text]
points: 100
minutes: 600
---

## The brief

Act as the security lead for a small system **you own or build yourself**, and deliver an assessment, the fixes and a response plan. Choose one:

- a small web application you wrote (for example from the Python, Web or SQL courses), running on your own Linux VM;
- the notes app from the module 4 practice, extended into a small web app with a login, running on your own VM;
- a home or small-office setup you're responsible for: a router, a few computers, a NAS or a Linux server.

Everything you test must be yours. Don't scan or probe anything else.

## Your tasks

### 1. Scope and assets (10 points)

Describe the system in half a page: what it does, who uses it, where it runs. List its assets and say which CIA property matters most for each.

### 2. Threat model (20 points)

- A data flow diagram with trust boundaries.
- At least 12 STRIDE threats, scored with likelihood × impact.
- The top five threats with chosen treatments.

### 3. Assessment (20 points)

Collect evidence of the current state, before fixing anything:

- an Nmap scan of your system and a list of listening services (`ss -tulpn`);
- the effective SSH and firewall settings, and update status;
- a Lynis audit (for a Linux system) or the equivalent checks for your setup;
- for a web app: a review of your code for the OWASP Top 10:2025 categories, with at least five specific findings (or explicit "checked, not found" notes), and a dependency scan (`pip-audit` or `npm audit`).

Present the findings in a table: finding, evidence, OWASP category or CIA property, severity.

### 4. Fixes (25 points)

Fix at least **eight** findings, covering both the system (updates, accounts, SSH, firewall, services, brute-force protection, backups) and, if you chose an application, the code (access control, injection, password storage, secrets, error handling, logging). For each: what you changed, and evidence that it worked (a second scan, a test, a log line). Show a before-and-after table.

### 5. Detection and response (15 points)

- Show that security events are logged: a failed login, a refused SSH password attempt, or an authorisation failure in your app.
- Write a one-page **incident response playbook** for the most likely incident in your threat model, with who does what in containment, eradication and recovery.
- Do a **restore test** of your backups and record how long it took.

### 6. Reflection (10 points)

In half a page: which three risks remain, why you accepted them for now, and what you'd do next with more time or money.

## What to hand in

One report (PDF or a shared link) containing all six sections, with screenshots and command output as evidence, plus your fixed code or configuration files in a zip or repository.

## How it's graded

| Section | Points |
| --- | --- |
| 1. Clear scope and assets with CIA priorities | 10 |
| 2. Complete threat model with scored threats and treatments | 20 |
| 3. Evidence-based assessment with a findings table | 20 |
| 4. At least eight fixes, each verified, with before and after | 25 |
| 5. Working logging, a realistic playbook and a timed restore test | 15 |
| 6. Honest reflection on remaining risks | 10 |
| **Total** | **100** |
