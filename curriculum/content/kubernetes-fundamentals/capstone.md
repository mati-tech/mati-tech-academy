---
title: "Capstone: run a production-style application on Kubernetes"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Deploy a real multi-service application (your own, or an open-source demo such as a shop, a blog with an API, or Google's "Online Boutique") on Kubernetes the way a production team would: reliable, secure, observable and delivered from Git. A local cluster is fine; a managed cluster with free credits earns no extra points but is welcome.

## Requirements

**Application**

- At least three services (for example frontend, API and worker), a database and one scheduled task.
- Images you build (or pin) by digest or immutable tag, scanned, running as non-root.

**Workloads and networking**

- Deployments with ≥ 2 replicas, rolling updates, PDBs and topology spread; a StatefulSet or operator (or managed database) for data with tested backup and restore; a CronJob.
- Services, and HTTP exposure through the Gateway API or Ingress with TLS (cert-manager, self-signed or Let's Encrypt staging is fine locally).
- Probes on every service; requests and memory limits from measurements; an HPA on at least one service.

**Configuration and security**

- ConfigMaps (versioned or hashed) and secrets from External Secrets, Sealed Secrets or SOPS; nothing secret in plain Git.
- Namespaces with quotas and limit ranges; restricted Pod Security enforced; per-app ServiceAccounts; RBAC for a developer group and a read-only group.
- Default-deny NetworkPolicies with explicit allows.

**Operations**

- Prometheus and Grafana (kube-prometheus-stack) with a dashboard for your app and at least three alert rules on symptoms.
- Central logs (for example Loki with Grafana Alloy or Fluent Bit) or a documented equivalent.
- A troubleshooting runbook covering five failure scenarios you actually tested.

**Delivery**

- Manifests as Helm and/or Kustomize in Git; dev and prod environments.
- Argo CD or Flux syncing from Git; one promotion from dev to prod by pull request and one rollback by revert, demonstrated.
- CI that builds, tests, scans and pushes images and updates the deploy repository (or opens a PR).

## What to hand in

1. Links to the application and deploy repositories with a README (architecture diagram, how to set up the cluster and bootstrap GitOps).
2. Evidence: screenshots or output for rollouts, scaling, a NetworkPolicy blocking traffic, an alert firing, a backup restore, a promotion and a rollback.
3. A written report (1,000–1,500 words): design decisions, security measures and the threats they address, problems you met and how you solved them, what it would cost on a managed cluster, and what you'd do next.

## How it's graded

| Criterion | Points |
| --- | --- |
| Workloads: correct types, replicas, rolling updates, PDBs, spread, data with backups | 20 |
| Networking: Services, Gateway/Ingress with TLS | 10 |
| Reliability: probes, resources from measurement, autoscaling | 15 |
| Security: secrets, Pod Security, RBAC, NetworkPolicies, images | 20 |
| Observability: metrics, dashboards, alerts, logs, runbook | 15 |
| Delivery: Helm/Kustomize, GitOps, CI, promotion and rollback | 15 |
| README and report quality | 5 |

## Tips

- Get one service through the whole path (build → Git → GitOps → running) first, then add the rest.
- Keep everything in Git from day one; rebuild your local cluster from scratch at least once to prove it.
- Don't use real customer data.
