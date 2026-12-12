---
title: Playbooks, roles and templates
module: 5
position: 2
minutes: 40
objectives:
  - Write playbooks with plays, tasks, handlers and variables
  - Generate configuration files from Jinja2 templates
  - Organise reusable roles and use Ansible Galaxy collections
  - Protect secrets with Ansible Vault and test playbooks
skills: [configuration-management]
sources:
  - title: "Ansible documentation: Intro to playbooks"
    url: https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html
  - title: "Ansible documentation: Roles"
    url: https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html
  - title: "Ansible documentation: Templating (Jinja2)"
    url: https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_templating.html
  - title: "Ansible documentation: Protecting sensitive data with Ansible Vault"
    url: https://docs.ansible.com/ansible/latest/vault_guide/index.html
---

## Why this matters

Playbooks are where Ansible becomes infrastructure as code: a versioned file that turns a fresh Ubuntu server into a configured web server, the same way every time, and that you can re-run safely to fix drift.

## A playbook

```yaml
# site.yml
- name: Configure web servers
  hosts: web
  become: true
  vars:
    site_name: mati-tech Academy
    app_port: 8000

  tasks:
    - name: Install nginx
      ansible.builtin.apt:
        name: nginx
        state: present
        update_cache: true
        cache_valid_time: 3600

    - name: Write the site configuration
      ansible.builtin.template:
        src: templates/site.conf.j2
        dest: /etc/nginx/sites-available/academy.conf
        owner: root
        group: root
        mode: "0644"
      notify: Reload nginx

    - name: Enable the site
      ansible.builtin.file:
        src: /etc/nginx/sites-available/academy.conf
        dest: /etc/nginx/sites-enabled/academy.conf
        state: link
      notify: Reload nginx

    - name: Remove the default site
      ansible.builtin.file:
        path: /etc/nginx/sites-enabled/default
        state: absent
      notify: Reload nginx

    - name: Make sure nginx is running and enabled
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true

  handlers:
    - name: Reload nginx
      ansible.builtin.service:
        name: nginx
        state: reloaded
```

```bash
ansible-playbook -i inventory.yml site.yml --check --diff    # preview
ansible-playbook -i inventory.yml site.yml                    # apply
ansible-playbook -i inventory.yml site.yml                    # again: should show changed=0
```

- A **play** maps hosts to tasks; a playbook is a list of plays.
- Each **task** calls one module with a descriptive `name`. Use full module names (`ansible.builtin.apt`).
- **Handlers** run once at the end of the play, only if a task that **notifies** them reported `changed`. nginx reloads only when its configuration actually changed.
- The second run reporting `changed=0` is the proof of idempotence.

## Templates

`templates/site.conf.j2` uses Jinja2: `{{ }}` for values and `{% %}` for logic (different from Terraform's `${ }` templates):

```jinja
# Managed by Ansible. Manual changes will be overwritten.
server {
    listen 80;
    server_name {{ inventory_hostname }};

    location / {
        proxy_pass http://127.0.0.1:{{ app_port }};
        proxy_set_header Host $host;
    }
{% for path in static_paths | default([]) %}
    location /{{ path }}/ {
        root /var/www/{{ site_name | lower | replace(' ', '-') }};
    }
{% endfor %}
}
```

With `site_name: mati-tech Academy`, `app_port: 8000` and `static_paths: [css, img]`, the rendered file for `web1.example.internal` begins:

```text
# Managed by Ansible. Manual changes will be overwritten.
server {
    listen 80;
    server_name web1.example.internal;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
    }
    location /css/ {
        root /var/www/mati-tech-academy;
    }
```

(Ansible's template module trims the newline after `{% %}` tags, so no blank lines appear.) Many modules accept a `validate:` command that checks the new file before it replaces the old one, for example `validate: /usr/sbin/sshd -t -f %s` for SSH. For an nginx site file, which can't be checked on its own, run `nginx -t` in a task or handler before reloading, so a bad template can't take the site down.

## Variables, conditions and loops

```yaml
- name: Create application users
  ansible.builtin.user:
    name: "{{ item.name }}"
    groups: "{{ item.groups }}"
    shell: /bin/bash
  loop:
    - { name: deploy, groups: www-data }
    - { name: monitor, groups: adm }

- name: Install packages only on Ubuntu
  ansible.builtin.apt:
    name: [git, curl, unattended-upgrades]
    state: present
  when: ansible_facts['distribution'] == "Ubuntu"

- name: Run the database migration once
  ansible.builtin.command: /opt/app/bin/migrate
  register: migrate
  changed_when: "'Applied' in migrate.stdout"
  run_once: true
```

Variables have a precedence order (from role defaults, lowest, to `-e` extra vars, highest); keep them simple: defaults in roles, environment values in `group_vars`.

## Roles

A **role** packages tasks, handlers, templates and defaults for one purpose:

```text
roles/
  nginx/
    defaults/main.yml      # default variables (lowest priority)
    tasks/main.yml
    handlers/main.yml
    templates/site.conf.j2
    meta/main.yml          # dependencies, supported platforms
```

```yaml
# site.yml
- name: Web servers
  hosts: web
  become: true
  roles:
    - common
    - nginx
    - role: app
      vars:
        app_version: "1.8.2"
```

Create the skeleton with `ansible-galaxy role init roles/nginx`. Community roles and collections come from **Ansible Galaxy**; list them with pinned versions in `requirements.yml` and install with `ansible-galaxy install -r requirements.yml`.

## Secrets with Ansible Vault

```bash
ansible-vault create group_vars/prod/vault.yml      # encrypted file, edited in your editor
ansible-playbook site.yml --ask-vault-pass           # or --vault-password-file from a secret store in CI
```

A common pattern: `vault.yml` holds `vault_db_password`, and `vars.yml` sets `db_password: "{{ vault_db_password }}"`, so it's clear where values come from. Mark tasks that handle secrets with `no_log: true` so values don't appear in output. You can also read secrets at runtime from a secrets manager with lookup plugins.

## Testing

- `ansible-playbook --syntax-check` and **ansible-lint** in CI.
- `--check --diff` against staging before production.
- **Molecule** tests roles in containers or VMs: create, converge, run twice to check idempotence, verify, destroy.
- Roll out gradually: `serial: 1` (or `"25%"`) updates hosts in batches so a bad change doesn't hit every server at once.

## Common mistakes

- **Handlers that never run** because the task didn't report changed, or that run too late (use `meta: flush_handlers` if needed).
- **`shell` with `changed_when` missing**, so every run reports changes.
- **Secrets in plain-text `group_vars`** committed to Git.
- **Editing managed files by hand** on servers; the next run overwrites them.

## Try it

1. Why does the playbook use a handler to reload nginx instead of a task that always restarts it?
2. Write a task that ensures the line `PermitRootLogin no` is in `/etc/ssh/sshd_config` and reloads sshd only if it changed.

Possible answers: 1. The handler runs only when the configuration changed, once per play, so re-running the playbook doesn't disturb a healthy service. 2. An `ansible.builtin.lineinfile` task with `path: /etc/ssh/sshd_config`, `regexp: '^#?PermitRootLogin'`, `line: 'PermitRootLogin no'`, `validate: '/usr/sbin/sshd -t -f %s'` and `notify: Reload sshd`, plus a handler using `ansible.builtin.service` with `name: ssh` (on Ubuntu) and `state: reloaded`.

## Summary

- Playbooks map hosts to tasks; handlers react to changes; a second run with `changed=0` shows idempotence.
- Templates (Jinja2) generate configuration from variables; validate before reloading services.
- Roles package reusable configuration; pin Galaxy dependencies.
- Vault and `no_log` protect secrets; lint, check mode, Molecule and `serial` make changes safe.

## Key terms

- **Playbook / play / task:** A YAML file / a mapping of hosts to tasks / one module call.
- **Handler:** A task that runs when notified by a changed task.
- **Template:** A Jinja2 file rendered with variables.
- **Role:** A reusable bundle of tasks, handlers, templates and defaults.
- **Ansible Vault:** Encryption for secret variable files.
- **Molecule:** A framework for testing Ansible roles.
