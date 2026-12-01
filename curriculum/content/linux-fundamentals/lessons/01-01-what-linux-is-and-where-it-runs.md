---
title: What Linux is and where it runs
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain what the Linux kernel is and what a distribution adds
  - Name common distributions and where Linux runs
  - Choose a way to get a Linux system to practise on (WSL, a virtual machine or a cloud server)
skills: [linux-shell-files]
sources:
  - title: "The Linux Kernel Archives"
    url: https://www.kernel.org/
  - title: "Microsoft Learn: How to install Linux on Windows with WSL"
    url: https://learn.microsoft.com/en-us/windows/wsl/install
  - title: "Ubuntu: Install Ubuntu on WSL 2"
    url: https://ubuntu.com/wsl/docs/latest/howto/install-ubuntu-wsl2/
---

## Why this matters

Most servers that run websites, cloud platforms, containers and supercomputers run **Linux**, and so does every Android phone. If you want to work in system administration, DevOps, cloud, cybersecurity or back-end development, you'll spend much of your day in a Linux terminal. Even developers who use Windows or macOS deploy their code to Linux servers. This course gets you comfortable there.

## The kernel and the distribution

Strictly speaking, **Linux** is a **kernel**: the core of an operating system that manages the processor, memory, devices and files (the operating systems lesson in Computer Fundamentals). Linus Torvalds started it in 1991, and it's developed openly by thousands of people and companies. Its source code is published at kernel.org.

A kernel alone isn't something you can use. A **distribution** ("distro") packages the kernel with everything else:

- the **shell** and basic commands (`ls`, `cp`, `grep`…), many of them from the GNU project;
- a **package manager** to install software (module 4);
- system services, configuration tools, and often a graphical desktop.

| Distribution | Known for | Package manager |
| --- | --- | --- |
| **Ubuntu** | Popular on desktops, servers and in the cloud; beginner-friendly | `apt` |
| **Debian** | Stable; the base Ubuntu is built on | `apt` |
| **Fedora** | Recent software; sponsored by Red Hat | `dnf` |
| **Red Hat Enterprise Linux (RHEL)**, Rocky Linux, AlmaLinux | Enterprise servers with long support | `dnf` |
| **Arch Linux** | Build-it-yourself, always the newest versions | `pacman` |
| **Alpine Linux** | Very small; common in containers | `apk` |

They share the same kernel and almost all the same commands, so what you learn on one works on the others. This course uses **Ubuntu**.

Linux is **free and open-source software**: anyone can use it, study the code, change it and share it, under licences such as the GNU GPL.

## Where Linux runs

- **Servers and the cloud:** web servers, databases and the virtual machines rented from cloud providers are mostly Linux.
- **Containers:** Docker and Kubernetes are built on Linux kernel features.
- **Phones and devices:** Android uses the Linux kernel; so do many routers, TVs, cars and other embedded systems.
- **Desktops:** fewer people use Linux on their personal computers, but it's popular with developers.

## Getting a Linux system to practise on

You need a Linux terminal for this course. Choose one:

| Option | Good for | How |
| --- | --- | --- |
| **WSL** (Windows Subsystem for Linux) | Windows 10 (version 2004 or newer) and Windows 11 users | In PowerShell **as administrator**: `wsl --install`, then restart. It installs Ubuntu by default; on first start you create a Linux username and password |
| **Virtual machine** | Any computer with enough RAM (8 GB or more is comfortable) | Install free virtualisation software such as VirtualBox, then install Ubuntu from its ISO file |
| **A cloud server** | Practising like a real administrator | Rent the smallest Linux virtual machine from a cloud provider and connect with SSH (module 5) |
| **A Linux computer** | If you already have one, or an old laptop to spare | Install Ubuntu alongside or instead of the current system |

macOS is a Unix system with a similar terminal, so many commands work there too, but administration (users, services, packages) is different. Mac users should use a virtual machine or a cloud server for this course.

```powershell
wsl --install
```

> [!WARNING]
> Installing Linux **alongside** Windows on the same disk (dual boot) changes your disk's partitions. Back up first, or start with WSL or a virtual machine, which can't harm your existing system.

## Try it

Set up one of the options above, open a terminal and run:

```bash
uname -a
cat /etc/os-release
```

`uname -a` shows the kernel version; `/etc/os-release` shows the distribution and its version.

## Summary

- Linux is a kernel; a distribution adds the shell, tools, package manager and more.
- Ubuntu, Debian, Fedora, RHEL-compatible distributions, Arch and Alpine are common; their commands are nearly identical.
- Linux runs most servers, cloud machines and containers, and Android devices.
- Practise with WSL on Windows, a virtual machine, a cloud server, or a Linux computer.

## Key terms

- **Kernel:** The core of an operating system, managing hardware and processes.
- **Distribution:** The Linux kernel packaged with tools, a package manager and other software.
- **Open source:** Software whose source code anyone may read, change and share.
- **WSL:** A Windows feature that runs a real Linux system inside Windows.
- **Virtual machine:** A simulated computer running inside your real one.
