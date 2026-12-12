---
title: Configuration management with Ansible
module: 5
position: 1
minutes: 30
objectives:
  - Explain what configuration management does and how Ansible works without agents
  - Install Ansible and write an inventory with groups and variables
  - Run ad-hoc commands and modules safely
  - Explain idempotence in Ansible modules
skills: [configuration-management]
sources:
  - title: "Ansible documentation: Getting started"
    url: https://docs.ansible.com/ansible/latest/getting_started/index.html
  - title: "Ansible documentation: How to build your inventory"
    url: https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html
  - title: "Ansible documentation: Introduction to ad hoc commands"
    url: https://docs.ansible.com/ansible/latest/command_guide/intro_adhoc.html
---

## Why this matters

Terraform creates the server; something must install packages, write configuration files, create users and keep services running, on 3 servers or 300, identically. Doing it by hand over SSH is slow and inconsistent. Ansible describes that configuration as code and applies it to many machines at once.

## How Ansible works

- **Agentless:** Ansible connects over **SSH** (or WinRM/SSH for Windows) and runs small programs (modules) on the target, then removes them. The targets only need SSH and Python.
- **Control node:** the machine running Ansible (your laptop, a CI runner). Linux, macOS or WSL; not native Windows.
- **Inventory:** the list of managed hosts, grouped.
- **Modules:** units of work (`apt`, `dnf`, `copy`, `template`, `service`, `user`, `file`, `win_feature`…). Thousands more come in **collections** (`community.general`, `amazon.aws`, `ansible.windows`).
- **Playbooks:** YAML files describing desired state (next lesson).

Install: `pipx install --include-deps ansible` (or `python3 -m pip install --user ansible`), then `ansible --version`.

## Inventory

```ini
# inventory.ini
[web]
web1.example.internal
web2.example.internal ansible_host=10.10.0.12

[db]
db1.example.internal

[prod:children]
web
db

[all:vars]
ansible_user=ubuntu
```

The same in YAML, with group variables kept in files:

```yaml
# inventory.yml
all:
  vars:
    ansible_user: ubuntu
  children:
    web:
      hosts:
        web1.example.internal:
        web2.example.internal:
          ansible_host: 10.10.0.12
    db:
      hosts:
        db1.example.internal:
```

```text
group_vars/
  all.yml        # variables for every host
  web.yml        # variables for the web group
host_vars/
  db1.example.internal.yml
```

For clouds, **dynamic inventory** plugins (for example `amazon.aws.aws_ec2`) list hosts from the API by tag, so new servers appear automatically.

Check the inventory: `ansible-inventory -i inventory.yml --graph`.

## Ad-hoc commands

One-off tasks with the `ansible` command:

```bash
ansible all -i inventory.yml -m ping                         # can we reach and run Python?
ansible web -i inventory.yml -m command -a "uptime"
ansible web -i inventory.yml -m apt -a "name=htop state=present" --become   # --become = sudo
ansible db -i inventory.yml -m setup -a "filter=ansible_distribution*"      # gather facts
```

`ping` here isn't ICMP: it checks SSH login and Python. `--become` runs with privilege escalation (sudo).

## Idempotence

Most modules check before acting: `apt name=htop state=present` installs htop only if it's missing; running it again reports `ok` instead of `changed`. Output is colour-coded: green **ok** (already right), yellow **changed**, red **failed**.

The `command` and `shell` modules are **not** idempotent: they run every time and report `changed`. Prefer a specific module; if you must use `command`, add `creates:` or `changed_when:` (next lesson).

Add `--check` to see what would change without changing anything, and `--diff` to see file differences.

## ansible.cfg

```ini
# ansible.cfg in the project folder
[defaults]
inventory = inventory.yml
host_key_checking = True
forks = 20
```

Keep it in the project so everyone uses the same settings, and keep host key checking on outside throwaway labs.

## Common mistakes

- **Using `shell` for everything** instead of modules, losing idempotence.
- **Running ad-hoc changes on production** that never make it into playbooks (drift again).
- **Turning off host key checking** permanently.
- **Hard-coding IP addresses** instead of using a dynamic inventory for cloud servers.

## Try it

1. Write an INI inventory with groups `app` (app1, app2) and `cache` (redis1), and a parent group `staging` containing both.
2. You run `ansible app -m command -a "mkdir /opt/data" --become` twice. What happens the second time, and what's better?

Possible answers: 1. `[app]` with app1 and app2; `[cache]` with redis1; `[staging:children]` with app and cache. 2. The second run fails because the directory exists (and the first reports changed regardless). Better: `-m file -a "path=/opt/data state=directory"`, which is idempotent.

## Summary

- Ansible is agentless: it uses SSH and Python on targets, from a Linux/macOS/WSL control node.
- Inventories group hosts and hold variables; dynamic inventories read hosts from clouds.
- Modules are idempotent (ok vs changed); `command`/`shell` are not by default.
- Use `--check --diff` to preview changes.

## Key terms

- **Control node / managed node:** The machine running Ansible / the machines it configures.
- **Inventory:** The list of hosts and groups.
- **Module:** A unit of work Ansible runs on a host.
- **Ad-hoc command:** A single module run from the command line.
- **become:** Privilege escalation, usually sudo.
- **Facts:** Information Ansible gathers about hosts.
