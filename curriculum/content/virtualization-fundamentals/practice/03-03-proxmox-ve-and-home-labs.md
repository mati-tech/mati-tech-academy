---
title: Manage VMs with a real platform
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

1. Install Proxmox VE (on spare hardware, or nested in a VM if your hypervisor supports nested virtualization) or use KVM with libvirt.
2. Create VMs both through the web interface or virt-manager and through the command line (`qm` or `virsh`); export one VM's configuration or domain XML and explain its main elements.
3. Automate the creation of a VM from a template with a script, Ansible or Terraform.
4. Write a short comparison of Proxmox VE, vSphere and Hyper-V for a 50-person organisation, citing current licensing information.

## What to hand in

A link to your scripts and configuration files, and a text answer with your comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working platform and VMs | 4 |
| Configuration explained | 3 |
| Automated VM creation | 5 |
| Platform comparison with sources | 3 |
