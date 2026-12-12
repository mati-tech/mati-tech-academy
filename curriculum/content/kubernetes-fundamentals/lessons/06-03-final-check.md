---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a production-ready deployment of an application on Kubernetes
  - Show the course outcomes in a final quiz
skills: [kubernetes-workloads, kubernetes-networking-storage, kubernetes-operations-security, container-security]
sources:
  - title: "Kubernetes documentation"
    url: https://kubernetes.io/docs/home/
  - title: "Kubernetes documentation: Production environment"
    url: https://kubernetes.io/docs/setup/production-environment/
---

## You've reached the end

You started with "what is a cluster?". Now you can run applications on Kubernetes with Deployments and StatefulSets, expose them with Services, Ingress and Gateway, configure them, give them storage, keep them healthy and scaled, secure them with RBAC, Pod Security and NetworkPolicies, troubleshoot them, and deliver them with Helm, Kustomize and GitOps. The final quiz checks the ideas; the capstone puts them together.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Basics | Explain the control plane, nodes and reconciliation; use kubectl and contexts; read Pod status |
| 2. Running and exposing | Use Deployments with rolling updates and rollbacks; Services and DNS; Ingress, Gateway API and cert-manager |
| 3. Config and storage | Use ConfigMaps and Secrets safely; PVCs, StorageClasses and StatefulSets; Jobs, CronJobs and DaemonSets |
| 4. Reliability | Configure probes, requests and limits; autoscale; spread replicas; organise with namespaces, labels and quotas |
| 5. Security and operations | Apply RBAC, service accounts, Pod Security, securityContext and NetworkPolicies; troubleshoot; monitor |
| 6. Delivery | Package with Helm, customise with Kustomize, deploy with GitOps, run managed clusters and upgrades |

## A production-ready checklist for one service

```text
Image          pinned digest or immutable tag, scanned, non-root, from a trusted registry
Workload       Deployment with ≥ 2 replicas, rolling update (maxUnavailable 0), PDB
Health         startup / readiness / liveness probes (liveness checks only the process)
Resources      requests from measurements; memory limit; HPA on a meaningful metric
Placement      topology spread across zones and nodes
Config         ConfigMap (versioned or hashed); secrets via External Secrets
Network        Service + HTTPRoute/Ingress with TLS; NetworkPolicies (default deny + allows)
Security       own ServiceAccount, no token unless needed, restricted Pod Security, RBAC by group
Data           managed database or operator; backups tested
Observability  metrics (RED), central logs, alerts on symptoms, dashboards
Delivery       Helm or Kustomize in Git, GitOps sync, promotion by PR, rollback by revert
```

Check you can explain each line and what would happen without it.

## Where to go next

- **Monitoring and observability**, **CI/CD pipelines** and **infrastructure as code** for the rest of the platform.
- Service meshes (Istio, Linkerd, Cilium) for mTLS and traffic control; platform engineering with internal developer portals.
- Certifications: CNCF's KCNA (foundations), CKAD (developers), CKA (administrators) and CKS (security).

## Common mistakes to avoid from now on

- `latest` tags, no probes, no requests.
- Privileged containers, cluster-admin for everyone, open networks.
- Secrets in plain Git; manual kubectl changes in GitOps-managed clusters.
- Skipped upgrades and untested backups.

## Try it

Take the checklist above and apply it to an application you deployed in this course. Score it line by line and fix the three weakest points.

## Summary

- Kubernetes keeps declared state true: workloads, networking, config and storage are all objects.
- Reliability comes from probes, resources, replicas, spreading and autoscaling; security from RBAC, Pod Security, NetworkPolicies and trusted images.
- Operate with a debugging method, metrics and logs; deliver through Git with Helm/Kustomize and GitOps.

## Key terms

- **Production readiness:** Meeting reliability, security and operability requirements before serving real users.
- **Platform engineering:** Building shared, self-service infrastructure for development teams.
