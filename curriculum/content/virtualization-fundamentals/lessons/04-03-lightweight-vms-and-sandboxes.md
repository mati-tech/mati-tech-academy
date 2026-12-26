---
title: Lightweight VMs and sandboxes
module: 4
position: 3
minutes: 35
objectives:
  - Describe microVMs such as Firecracker
  - Explain sandboxed runtimes
  - Match isolation to workloads
skills: [virtual-infrastructure-operations]
sources:
  - title: "Agache et al.: Firecracker, lightweight virtualization for serverless applications (NSDI 2020)"
    url: https://www.usenix.org/conference/nsdi20/presentation/agache
  - title: "gVisor documentation"
    url: https://gvisor.dev/docs/
  - title: "Kata Containers documentation"
    url: https://katacontainers.io/docs/
---

## Why this matters

Cloud providers face a dilemma: serverless functions and multi-tenant containers need to start in milliseconds and pack thousands per host (like containers), but strangers' code must be isolated as strongly as with VMs. **Lightweight virtualization** answers it: **microVMs** strip a VM down to the essentials so it boots fast with tiny overhead, and **sandboxed runtimes** put an extra kernel-like layer between containers and the host. AWS Lambda and Fargate run on Firecracker microVMs; Google uses gVisor for services such as Cloud Run's first-generation environment; Kata Containers integrates VM isolation into Kubernetes.

## The options

| Technology | How it isolates | Trade-offs |
|---|---|---|
| **Firecracker** (AWS, open source) | Minimal KVM-based VMM in Rust with a handful of virtio devices; no BIOS, no PCI | Very fast boot and small overhead; limited device support |
| **Cloud Hypervisor** | Similar Rust-based minimal VMM | Broader device support |
| **Kata Containers** | Runs each pod or container inside a lightweight VM, as an OCI runtime for Kubernetes | VM-level isolation with container workflows; some overhead |
| **gVisor** | A user-space "application kernel" (Sentry) that intercepts system calls | No hardware virtualization needed; system-call-heavy workloads slower |
| **WebAssembly runtimes** | Sandboxed bytecode with capability-based access | Very light; apps must be compiled to Wasm |

The Firecracker paper (NSDI 2020) reports boot times around 125 ms and memory overhead under 5 MiB per microVM, which is what makes running thousands of them per host practical.

## Density versus isolation

The example estimates how many tenant workloads fit on one host with 256 GiB of memory, for a function needing 128 MiB, under different isolation choices (Firecracker's overhead from the paper; the others illustrative), and shows the effect of boot time on cold starts:

```python
host_mib = 256 * 1024
workload_mib = 128
options = [("plain container", 2, 0.05), ("Firecracker microVM", 5, 0.125), ("Kata-style lightweight VM", 40, 0.5), ("full VM with a general-purpose OS", 512, 20.0)]
reserved = 8 * 1024                                       # host OS and hypervisor
print(f"{'isolation':36} {'overhead MiB':>12} {'fit per host':>13} {'cold start s':>13}")
for name, overhead, boot_s in options:
    fit = (host_mib - reserved) // (workload_mib + overhead)
    print(f"{name:36} {overhead:12d} {fit:13,d} {boot_s:13.3f}")
requests_cold = 2000                                      # cold starts per hour for a bursty service
for name, _, boot_s in options:
    print(f"{name:36} adds {requests_cold * boot_s / 60:6.1f} user-minutes of waiting per hour of cold starts")
```

```text
isolation                            overhead MiB  fit per host  cold start s
plain container                                 2         1,953         0.050
Firecracker microVM                             5         1,909         0.125
Kata-style lightweight VM                      40         1,511         0.500
full VM with a general-purpose OS             512           396        20.000
plain container                      adds    1.7 user-minutes of waiting per hour of cold starts
Firecracker microVM                  adds    4.2 user-minutes of waiting per hour of cold starts
Kata-style lightweight VM            adds   16.7 user-minutes of waiting per hour of cold starts
full VM with a general-purpose OS    adds  666.7 user-minutes of waiting per hour of cold starts
```

MicroVMs keep almost the density of containers (their small overhead costs only a few percent of capacity) while giving each workload its own kernel; full VMs with a general-purpose OS fit far fewer and take much longer to start, which matters for bursty serverless traffic. That's why providers that run untrusted code at scale moved to microVMs and sandboxes.

## Choosing isolation

- **Your own trusted services** on your own hosts: plain containers with good hardening (non-root, seccomp, read-only filesystems, user namespaces).
- **Multi-tenant platforms or untrusted code** (CI runners for public repositories, customer plugins, notebooks): VMs, microVMs (Firecracker, Kata) or gVisor.
- **Compliance-driven separation** (different customers, regulated data): separate VMs or hosts.
- **Mixed OS needs or legacy apps**: full VMs.

## Common mistakes

- **Running untrusted code in plain containers.**
- **Assuming microVMs support every device** (GPUs, special hardware often unsupported).
- **Ignoring system-call overhead** of gVisor for I/O-heavy workloads.
- **Choosing isolation by fashion** rather than threat model.
- **Forgetting the host** still needs patching and hardening.

## Try it

You run a CI service that builds code from any public GitHub repository. Which isolation would you choose for build jobs and why?

Possible answer: microVMs (Firecracker or Kata Containers) or full disposable VMs per job, because the code is untrusted and could try to escape a shared-kernel container and attack other customers' jobs or the host. MicroVMs keep start-up fast and density high; destroy each microVM after the job, give it no access to internal networks, limit resources, and keep the host kernel and VMM patched.

## Summary

- MicroVMs (Firecracker, Cloud Hypervisor) and VM-backed runtimes (Kata) combine VM isolation with near-container speed and density.
- Sandboxes such as gVisor intercept system calls in user space; Wasm runtimes sandbox compiled bytecode.
- Choose isolation by threat model: containers for trusted workloads, microVMs or VMs for untrusted or multi-tenant code.

## Key terms

- **MicroVM:** A minimal virtual machine optimised for fast boot and low overhead.
- **VMM:** Virtual machine monitor, the user-space part managing a VM.
- **Sandbox:** An environment restricting what code can access.
- **Cold start:** The delay when a new instance must start before serving a request.
- **Threat model:** A description of who might attack and how.
