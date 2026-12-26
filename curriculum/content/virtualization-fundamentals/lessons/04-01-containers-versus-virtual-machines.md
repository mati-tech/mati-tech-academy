---
title: Containers versus virtual machines
module: 4
position: 1
minutes: 40
objectives:
  - Explain namespaces
  - Compare containers and VMs
  - Choose the right isolation
skills: [virtual-infrastructure-operations]
sources:
  - title: "Linux man pages: namespaces(7)"
    url: https://man7.org/linux/man-pages/man7/namespaces.7.html
  - title: "Linux man pages: unshare(1)"
    url: https://man7.org/linux/man-pages/man1/unshare.1.html
  - title: "Open Container Initiative (OCI) specifications"
    url: https://opencontainers.org/
---

## Why this matters

Containers (Docker, Podman, Kubernetes pods, LXC) transformed how software is packaged and deployed, and they're often described as "lightweight VMs". They aren't: a VM has its own kernel on virtual hardware; a container is a group of ordinary processes on the **host's kernel**, isolated by kernel features. That difference explains why containers start in milliseconds and pack densely, why they can't run a different operating system kernel, and why their isolation is weaker than a VM's. Knowing what's underneath helps you choose the right tool and secure it.

## The building blocks

- **Namespaces** give a process its own view of a system resource:
  - **pid**: its own process tree (the container's first process is PID 1).
  - **net**: its own network interfaces, routes and firewall.
  - **mnt**: its own mount points and root filesystem.
  - **uts**: its own hostname.
  - **ipc**, **user** (root inside can map to an unprivileged user outside), **cgroup**, **time**.
- **cgroups** limit and account resources (CPU, memory, I/O, process counts): lesson 4.2.
- **Capabilities, seccomp, AppArmor/SELinux** restrict what processes may do.
- **Layered images** (OCI format) and union filesystems (overlayfs) provide the root filesystem.

## Namespaces by hand

Container runtimes call the same kernel features you can use with `unshare`. The example (running as root on this Linux machine) starts processes in new namespaces and compares what they see with the host:

```python
import subprocess
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, shell=isinstance(cmd, str)).stdout.strip()
host_procs = int(run("ps -e --no-headers | wc -l"))
inside = run(["unshare", "--uts", "--pid", "--fork", "--mount-proc", "sh", "-c",
              "hostname shop-container; echo hostname=$(hostname); echo my_pid=$$; echo processes=$(ps -e --no-headers | wc -l)"])
print("inside new uts+pid namespaces:", inside.replace("\n", ", "))
print(f"host still sees {host_procs} processes and its own hostname (unchanged: {run('hostname') != 'shop-container'})")
host_net = run("readlink /proc/self/ns/net"); new_net = run(["unshare", "--net", "readlink", "/proc/self/ns/net"])
print(f"network namespace: host {host_net}, new {new_net}")
print("interfaces in the new network namespace:", run(["unshare", "--net", "sh", "-c", "tail -n +3 /proc/net/dev | cut -d: -f1 | tr -d ' '"]))
print("kernel seen inside and outside:", run(["unshare", "--uts", "uname", "-r"]) == run("uname -r"))
```

```text
inside new uts+pid namespaces: hostname=shop-container, my_pid=1, processes=4
host still sees 75 processes and its own hostname (unchanged: True)
network namespace: host net:[4026531833], new net:[4026532263]
interfaces in the new network namespace: lo
kernel seen inside and outside: True
```

Inside the new namespaces the shell believes it's PID 1, sees only its own few processes, and has its own hostname, while the host is unaffected. The new network namespace has only a loopback interface until someone connects it (Docker adds a virtual Ethernet pair to a bridge). But the kernel version is identical: there is only one kernel. That's the essence of a container, and the reason a kernel vulnerability can let a process escape every container on a host.

## Containers versus VMs

| | Containers | Virtual machines |
|---|---|---|
| Kernel | Shared host kernel | Own kernel per VM |
| Start time | Milliseconds to seconds | Seconds to minutes |
| Density | Very high | Lower (each has an OS) |
| Isolation | Process-level; kernel shared | Hardware-level; strong |
| Operating systems | Same kernel family (Linux containers on Linux) | Any OS the hypervisor supports |
| Typical use | Microservices, CI jobs, packaging apps | Mixed OSes, legacy apps, strong tenant isolation, whole servers |

In practice they're combined: containers run inside VMs (Kubernetes nodes are usually VMs), giving each tenant or cluster a VM boundary and each application a container. Lightweight VMs (lesson 4.3) blur the line further.

## Common mistakes

- **Treating containers as security boundaries** equal to VMs for untrusted tenants.
- **Running containers as root** with all capabilities and no seccomp profile.
- **Expecting Windows apps in Linux containers** (or vice versa).
- **Using containers like VMs** (SSH daemons, many processes, manual patching inside).
- **Forgetting the host kernel** needs patching for container security.

## Try it

A university wants to give 200 students their own environment for a Linux course, and also run some Windows-only engineering software. What would you use for each, and why?

Possible answer: for the Linux course, containers (for example LXC system containers in Proxmox or Docker/Kubernetes workspaces) are efficient: 200 environments share the host kernel with low overhead, start quickly and can be reset from an image; isolate them with user namespaces, resource limits and per-student networks. For the Windows software, VMs (or a VDI pool), because Windows applications need a Windows kernel; give each user or group a VM from a template.

## Summary

- Containers are host processes isolated by namespaces and limited by cgroups, with layered images; VMs have their own kernels on virtual hardware.
- Namespaces give private views of processes, networks, mounts, hostnames and users; the kernel stays shared.
- Containers win on speed and density, VMs on isolation and OS flexibility; they're often combined.

## Key terms

- **Container:** An isolated group of processes sharing the host kernel.
- **Namespace:** A kernel feature giving processes a private view of a resource.
- **OCI image:** A standard format for container images.
- **User namespace:** Mapping root inside a container to an unprivileged user outside.
- **Container escape:** Breaking out of a container's isolation to the host.
