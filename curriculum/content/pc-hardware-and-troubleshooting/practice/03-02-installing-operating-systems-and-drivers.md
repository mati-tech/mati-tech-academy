---
title: Install an operating system in a virtual machine
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

Use VirtualBox, Hyper-V, VMware Workstation Player or UTM.

1. Download a Linux distribution ISO (Ubuntu or Fedora) and verify its SHA-256 checksum against the official file.
2. Create a VM with UEFI enabled and install the OS, documenting the partition layout and file systems it created.
3. Install updates and guest additions/tools (the VM's "drivers"); confirm display resolution and clipboard work.
4. Optionally install a Windows evaluation edition (free from Microsoft's Evaluation Center) in a second VM with TPM enabled, and note what Windows 11 requires from the VM.
5. Take a snapshot, break something (uninstall guest tools or a package), then restore the snapshot.

## What to hand in

A text answer with the checksum output, partition table (`lsblk -f` or Disk Management), driver/tools steps, Windows requirements notes (if done) and what the snapshot restore showed.

## How it's graded

| Criterion | Points |
| --- | --- |
| Checksum verified correctly | 3 |
| UEFI installation and partition explanation | 6 |
| Updates and drivers/tools installed | 5 |
| Snapshot break-and-restore | 4 |
| Clear documentation | 2 |
