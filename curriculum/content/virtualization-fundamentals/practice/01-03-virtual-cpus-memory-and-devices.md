---
title: Build and tune your first VMs
kind: homework
submit: [link, text]
points: 15
minutes: 150
---

## Task

1. Check that your computer supports hardware virtualization (for example `grep -E 'vmx|svm' /proc/cpuinfo` on Linux, or Task Manager on Windows) and install a hypervisor (VirtualBox, Hyper-V, KVM with virt-manager, or Proxmox VE).
2. Create two VMs from installation media: one Linux, one of your choice. Record the vCPU, memory, disk and NIC settings you chose and why.
3. Install guest tools or virtio drivers and compare boot time and a simple disk benchmark (for example `fio` or `dd`) with emulated versus paravirtual devices.
4. Overcommit memory deliberately (give the VMs more total memory than the host has) and describe what you observe on host and guests.

## What to hand in

A link to your notes or repository with screenshots and measurements, and a text answer with your observations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working VMs with justified settings | 4 |
| Driver comparison with measurements | 5 |
| Overcommit experiment and explanation | 4 |
| Clear documentation | 2 |
