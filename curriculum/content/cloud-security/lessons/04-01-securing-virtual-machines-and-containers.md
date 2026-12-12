---
title: Securing virtual machines and containers
module: 4
position: 1
minutes: 35
objectives:
  - Harden VM images and manage patching and vulnerabilities at scale
  - Secure container images, registries and runtimes
  - Apply key Kubernetes security controls in managed clusters
  - Detect threats on hosts and containers at runtime
skills: [cloud-security-posture]
sources:
  - title: "CIS Benchmarks for operating systems and Kubernetes"
    url: https://www.cisecurity.org/cis-benchmarks
  - title: "Amazon Inspector"
    url: https://docs.aws.amazon.com/inspector/latest/user/what-is-inspector.html
  - title: "Kubernetes documentation: Security checklist"
    url: https://kubernetes.io/docs/concepts/security/security-checklist/
  - title: "Falco"
    url: https://falco.org/docs/
---

## Why this matters

In IaaS and container platforms, everything above the hypervisor is yours: operating systems, packages, container images, runtime settings and cluster configuration. Unpatched VMs and vulnerable images are among the most exploited weaknesses, and a privileged container can hand an attacker the whole node and its cloud credentials.

## Virtual machines

- **Golden images:** build hardened images (CIS benchmark-based) with Packer or EC2 Image Builder / Azure Image Builder, scan them, and rebuild regularly. Prefer replacing instances with new images over patching in place (immutable infrastructure).
- **Patching:** automated patch management (AWS Systems Manager Patch Manager, Azure Update Manager, Google OS Config) for long-lived VMs, with maintenance windows and compliance reports.
- **Vulnerability scanning:** Amazon Inspector, Defender for Servers, Google VM Manager vulnerability reports, or agents like Wazuh; prioritise exploitable, internet-exposed vulnerabilities.
- **Access:** no open SSH/RDP; Session Manager, Azure Bastion or IAP; no shared keys; session logging.
- **Metadata protection:** IMDSv2 required; minimal instance roles.
- **Disk encryption**, host firewall, endpoint protection (EDR) on servers.

## Container images and registries

- **Minimal base images** (distroless, Alpine, slim) to reduce vulnerabilities; pin by digest; rebuild often.
- **Scan** images in CI and in the registry (Trivy, Grype, ECR/ACR/Artifact Registry scanning); block critical, fixable vulnerabilities from deploying.
- **No secrets in images.** Inspect layers: deleted files in later layers still exist in earlier ones.
- **Run as non-root**, read-only root filesystem, drop capabilities (see the Docker and Kubernetes courses).
- **Private registries** with least-privilege pull access; **sign** images and verify signatures at deployment (cosign, admission policies).

## Kubernetes in the cloud

Managed Kubernetes (EKS, AKS, GKE) secures the control plane; you secure the rest:

- **API server access:** private endpoint or IP allow-lists; authentication via cloud IAM/OIDC; RBAC with least privilege; audit logs enabled.
- **Workload identity** for pods (EKS Pod Identity, AKS/GKE Workload Identity), never node-wide credentials for applications; block pod access to the node's metadata endpoint.
- **Pod Security Standards** (restricted), **NetworkPolicies** (default deny), **admission policies** (Kyverno/Gatekeeper) for image sources, signatures and resource limits.
- **Secrets** from a secrets manager via CSI driver or External Secrets; envelope encryption of Kubernetes Secrets with KMS.
- **Node security:** managed node images (Bottlerocket, Azure Linux, Container-Optimized OS), automatic upgrades, minimal SSH.
- Upgrade Kubernetes versions before end of support.

## Runtime detection

Prevention isn't perfect; watch behaviour at runtime:

- **Falco** (open source), **GuardDuty Runtime Monitoring**, **Defender for Containers**, **GKE threat detection**: alert on shells spawned in containers, unexpected processes (crypto-miners), writes to sensitive paths, outbound connections to unusual destinations, privilege escalation attempts.

```yaml
# Falco rule (simplified): a shell started inside a container
- rule: Terminal shell in container
  desc: A shell was spawned in a container
  condition: spawned_process and container and proc.name in (bash, sh, zsh)
  output: "Shell in container (user=%user.name container=%container.name image=%container.image.repository cmd=%proc.cmdline)"
  priority: WARNING
```

Route alerts into your SIEM and incident response process.

## Common mistakes

- **Long-lived VMs patched by hand, or never.**
- **Privileged containers and hostPath mounts** for convenience.
- **Pods using the node's instance role** to call cloud APIs.
- **Public Kubernetes API endpoints** with broad access.

## Try it

1. Your vulnerability scanner reports 3,000 findings across 200 VMs. How do you prioritise and reduce them structurally?
2. List four settings that stop a compromised pod from taking over a cluster or its cloud account.

Possible answers: 1. Prioritise by exploitability (known exploited, EPSS), exposure (internet-facing first) and severity; then fix structurally: rebuild golden images with patches and replace instances, enable automated patching for long-lived VMs, remove unused packages and VMs; track by owner with deadlines. 2. Restricted Pod Security (no privileged, no hostPath, non-root, dropped capabilities); per-pod workload identity and blocked node metadata access; NetworkPolicies limiting traffic; least-privilege RBAC with no service account token mounted where unneeded (plus admission policies for trusted images).

## Summary

- VMs: hardened golden images, immutable replacement or automated patching, vulnerability scanning, no open admin ports, IMDSv2, EDR.
- Containers: minimal, scanned, signed images without secrets, non-root runtime settings, private registries.
- Kubernetes: private API, IAM-based auth and RBAC, workload identity, Pod Security, NetworkPolicies, admission control, KMS-encrypted secrets, upgrades.
- Runtime detection (Falco, GuardDuty, Defender) catches what prevention misses.

## Key terms

- **Golden image:** A hardened, approved base image.
- **Immutable infrastructure:** Replacing servers instead of changing them.
- **Image scanning:** Checking container images for known vulnerabilities.
- **Runtime security:** Detecting malicious behaviour in running workloads.
- **Falco:** An open-source runtime threat detection tool.
