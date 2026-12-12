---
title: Configure servers with an Ansible role
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Use one or two Linux machines: cloud servers from the previous task, local VMs (Multipass, Vagrant, VirtualBox) or containers with SSH.

1. Write an inventory with at least two groups and `group_vars`.
2. Create a role `webserver` (with `ansible-galaxy role init`) that installs nginx, deploys a site configuration from a Jinja2 template using at least two variables and a loop, removes the default site, and reloads nginx through a handler only when configuration changes.
3. Create a role `baseline` that creates a `deploy` user with an SSH key, sets `PermitRootLogin no` with `lineinfile` and validation, enables automatic security updates, and installs a list of packages from a variable.
4. Store one secret (for example a basic-auth password) with Ansible Vault and use it with `no_log: true`.
5. Run the playbook twice and show that the second run reports `changed=0`.
6. Run `ansible-lint` and fix the findings.

## What to hand in

A link to your repository (Vault file encrypted, no plain secrets) and a text answer with the output of both playbook runs, the lint result and a short explanation of how your handlers work.

## How it's graded

| Criterion | Points |
| --- | --- |
| Inventory with groups and variables | 3 |
| webserver role with template, loop and handler | 7 |
| baseline role with validated SSH hardening | 5 |
| Secret protected with Vault and no_log | 4 |
| Idempotent second run | 4 |
| Lint clean | 2 |
