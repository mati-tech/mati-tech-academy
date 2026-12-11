---
title: What containers are and why they matter
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Explain the "works on my machine" problem that containers solve
  - Describe what a container is and what it shares with its host
  - Compare containers with virtual machines
  - Name typical uses of containers
skills: [docker-containers]
sources:
  - title: "Docker documentation: What is a container?"
    url: https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/
  - title: "Docker documentation: Get started"
    url: https://docs.docker.com/get-started/
---

## Why this matters

"It works on my machine" is one of the oldest sentences in software. An app runs perfectly on the developer's laptop, then fails on the server: a different Python version, a missing library, another setting. Setting up a new teammate's computer takes a day. Running two apps that need different versions of the same database on one server is painful.

**Containers** solve this by packaging an application **together with everything it needs to run**: the right language version, libraries, system tools and settings. The package runs the same way on a laptop, a test server and in the cloud. Docker made containers easy to use, and today they're a standard part of how software is built and deployed.

## What a container is

A **container** is a running process (or a few processes) that is **isolated** from the rest of the computer:

- It has its **own filesystem**, with its own files and installed software, so it can contain Python 3.12 even if the computer has Python 3.10.
- It has its **own view of processes and network**: inside, it looks like the app is alone on the machine.
- Its **resources** (CPU, memory) can be limited.

But it isn't a whole separate computer. All containers on a machine **share the host's operating system kernel** (the core of the operating system). On Linux, the kernel features that make this isolation possible are called **namespaces** (separate views) and **control groups** (resource limits). Docker uses them for you.

The thing you package and share is an **image**: a read-only template with the files and settings. A container is a running instance of an image, in the way a running program is an instance of a program file. You'll meet images properly in lesson 1.3.

## Containers and virtual machines

A **virtual machine** (VM) emulates a whole computer: it runs its own full operating system on virtual hardware, on top of a **hypervisor**.

| | Virtual machine | Container |
| --- | --- | --- |
| Contains | A full guest operating system plus the app | The app and its dependencies; shares the host kernel |
| Typical size | Gigabytes | Megabytes to a few hundred megabytes |
| Start time | Tens of seconds to minutes | Usually well under a second to a few seconds |
| Isolation | Strong: separate kernels | Good, but weaker: one shared kernel |
| Can run another OS | Yes (Windows on Linux, etc.) | Only the host's kind of kernel (Linux containers need a Linux kernel) |

Because containers are small and start fast, you can run many on one machine and start or replace them in seconds. Because they share a kernel, their isolation is weaker than a VM's, which matters for security (lesson 5.1). In practice the two are often combined: cloud servers are VMs, and they run containers.

What about Windows and macOS? Most containers are Linux containers and need a Linux kernel. **Docker Desktop** on Windows and macOS quietly runs a small Linux VM and runs your containers inside it, so it feels native.

## What containers are used for

- **Consistent development environments:** everyone on the team runs the same database and tools with one command.
- **Deployment:** the same image is tested and then deployed, so "it worked in testing" means something.
- **Running several versions side by side:** PostgreSQL 15 for one project and 17 for another, without conflicts.
- **Trying software quickly:** run a database, a web server or a tool without installing it, then delete it completely.
- **Microservices and scaling:** many small services, each in its own container, started and stopped as demand changes (module 6).
- **CI pipelines:** tests run in clean containers every time.

## What containers don't do

- They don't make a badly written app reliable or secure on their own.
- They don't remove the need to understand the app's configuration.
- By default, data written inside a container disappears when the container is removed (lesson 2.3 shows how to keep it).

## Common mistakes

- **Treating a container like a small VM** you log into and maintain by hand. Containers are meant to be **replaced**, not repaired: change the image and start a new one.
- **Thinking containers give perfect isolation.** They share the host kernel.
- **Assuming any image runs anywhere.** A Linux image needs a Linux kernel; images built for x86 processors don't run natively on ARM (such as Apple's M chips) unless an ARM version exists or emulation is used.

## Try it

For each situation, would containers help? Why?

1. A team of five spends a day setting up every new laptop with the right database and tools.
2. A company must run a Windows-only desktop program on Linux servers.
3. A web app must be deployed identically to test and production servers.

Possible answers: 1. Yes: describe the tools and database in containers (Compose, module 4) and start them with one command. 2. No: Linux containers can't run a Windows program; that needs a Windows machine or a VM. 3. Yes: build one image, test it, then deploy exactly that image.

## Summary

- A container packages an app with its dependencies and runs it as isolated processes that share the host's kernel.
- An image is the read-only package; a container is a running instance of it.
- Containers are smaller and faster to start than VMs, with weaker isolation; Docker Desktop runs a Linux VM behind the scenes on Windows and macOS.
- Containers are for consistent environments, reliable deployment, side-by-side versions, quick experiments and scaling.

## Key terms

- **Container:** An isolated running process with its own filesystem, created from an image.
- **Image:** A read-only template containing an app, its dependencies and settings.
- **Kernel:** The core of the operating system, shared by all containers on a host.
- **Virtual machine (VM):** An emulated computer running its own full operating system.
- **Docker Desktop:** Docker's application for Windows and macOS (and Linux), which includes a Linux VM for running containers.
