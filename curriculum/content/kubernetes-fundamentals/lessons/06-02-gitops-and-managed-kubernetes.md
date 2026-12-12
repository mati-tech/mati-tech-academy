---
title: GitOps and managed Kubernetes
module: 6
position: 2
minutes: 30
objectives:
  - Explain GitOps and how Argo CD or Flux sync clusters from Git
  - Build a pipeline from commit to running Pods
  - Compare managed Kubernetes services and what they handle
  - Plan cluster upgrades and day-two operations
skills: [kubernetes-operations-security]
sources:
  - title: "OpenGitOps: GitOps principles"
    url: https://opengitops.dev/
  - title: "Argo CD documentation"
    url: https://argo-cd.readthedocs.io/en/stable/
  - title: "Flux documentation"
    url: https://fluxcd.io/flux/
  - title: "Kubernetes documentation: Version skew policy and releases"
    url: https://kubernetes.io/releases/
---

## Why this matters

With `kubectl apply` from laptops, nobody knows exactly what's running or who changed it, and credentials to production are everywhere. **GitOps** makes Git the single source of truth: an agent in the cluster applies whatever is in the repository and fixes drift, so a deployment is a reviewed merge and a rollback is a revert.

## GitOps principles

1. **Declarative:** the whole desired state is described (manifests, Helm values, Kustomize).
2. **Versioned and immutable:** stored in Git with full history.
3. **Pulled automatically:** an agent in the cluster fetches changes (no CI system needs cluster-admin credentials).
4. **Continuously reconciled:** the agent corrects drift, for example a manual `kubectl edit`.

## Argo CD

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop-prod
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/mati-tech/shop-deploy.git
    targetRevision: main
    path: k8s/overlays/prod            # Kustomize, Helm or plain YAML
  destination:
    server: https://kubernetes.default.svc
    namespace: shop-prod
  syncPolicy:
    automated:
      prune: true                      # delete resources removed from Git
      selfHeal: true                   # revert manual changes
    syncOptions: [CreateNamespace=true]
```

Argo CD's UI shows each application's sync and health status and a diff between Git and the cluster. **Flux** offers the same model with `GitRepository`, `Kustomization` and `HelmRelease` objects and is fully CLI/YAML driven. Both are CNCF graduated projects.

## From commit to Pods

A common two-repository flow:

```text
app repo:     commit ─► CI: test, build image, scan, push ghcr.io/mati-tech/shop-api:1.5.0 (or @sha256)
                                   │
                                   ▼  CI (or Renovate / Argo CD Image Updater / Flux image automation)
deploy repo:  PR "shop-api 1.5.0 to staging" ─► merged ─► Argo CD syncs staging
              PR "promote 1.5.0 to prod"     ─► reviewed and merged ─► Argo CD syncs prod
```

- CI never talks to the cluster: it only pushes images and opens pull requests.
- Promotion between environments is a change of tag in the overlay for that environment.
- **Rollback** = revert the commit. Don't `kubectl rollout undo` with self-heal on; the agent will re-apply Git.
- Secrets come from External Secrets or encrypted files (lesson 3.1), never plain in Git.

## Managed Kubernetes

| Service | Notes |
| --- | --- |
| Amazon EKS | Control plane per hour; node groups, Fargate, Karpenter, EKS Auto Mode |
| Azure AKS | Free control plane tier; Entra ID integration; Automatic mode |
| Google GKE | Standard and Autopilot (Google manages nodes; you pay per Pod) |
| DigitalOcean, Linode/Akamai, OVHcloud, Civo, regional providers | Simpler and often cheaper |
| On-premises | k3s, RKE2, Talos, kubeadm, OpenShift; you run everything |

The provider runs and patches the **control plane** (API server, etcd, backups). You still own: node upgrades (unless autopilot modes), add-ons (ingress/gateway, cert-manager, monitoring, External Secrets), RBAC, network policies, workloads, costs and backups of your data (Velero for cluster resources and volumes).

## Upgrades and day two

- Kubernetes releases a minor version about **three times a year**, each supported for roughly **14 months**. Plan an upgrade at least yearly; you can only upgrade **one minor version at a time**.
- Before upgrading: read the changelog for **removed APIs** (tools like `kubent` or `pluto` find deprecated APIs in your manifests), upgrade in staging first, check add-on compatibility.
- Upgrade the control plane, then node pools (rolling, respecting PodDisruptionBudgets).
- Keep the platform itself in Git too (add-ons as Argo CD/Flux applications, cluster as Terraform).
- Watch costs: right-size requests, use autoscaling and spot nodes for tolerant workloads, delete idle load balancers and volumes, and report cost per namespace/team (OpenCost, Kubecost, cloud reports).

## Common mistakes

- **CI pipelines holding cluster-admin credentials.**
- **Manual hotfixes with `kubectl`** that the GitOps agent silently reverts (or that drift if self-heal is off).
- **Skipping upgrades for years**, then facing several versions and removed APIs at once.
- **Assuming the provider backs up your application data.**

## Try it

1. During an incident someone runs `kubectl scale deploy/api --replicas=10` in a namespace managed by Argo CD with self-heal. What happens, and what should they do instead?
2. List the steps to upgrade a managed cluster from 1.32 to 1.34.

Possible answers: 1. Argo CD sees drift and scales back to the replicas in Git within minutes (unless an HPA manages replicas and the field is excluded). Instead, change the value in Git (fast-tracked review for incidents), or temporarily disable auto-sync for that application, document it, and restore Git afterwards. 2. Check release notes and removed APIs for 1.33 and 1.34 and fix manifests and Helm charts; check add-on compatibility; upgrade staging to 1.33, test, then production control plane and node pools to 1.33; repeat for 1.34 (one minor version at a time), watching PDBs and workloads after each step.

## Summary

- GitOps: declarative state in Git, pulled and reconciled by Argo CD or Flux; deploy by merge, roll back by revert.
- CI builds and pushes images and opens PRs; it never needs cluster credentials.
- Managed services run the control plane; you own nodes, add-ons, security, workloads, backups and cost.
- Upgrade regularly, one minor version at a time, after checking removed APIs.

## Key terms

- **GitOps:** Operating systems from Git, with agents that pull and reconcile desired state.
- **Argo CD / Flux:** GitOps controllers for Kubernetes.
- **Self-heal:** Automatically reverting changes not in Git.
- **Prune:** Deleting cluster resources that were removed from Git.
- **Managed Kubernetes:** A service where the provider operates the control plane.
- **Velero:** A tool for backing up and restoring Kubernetes resources and volumes.
