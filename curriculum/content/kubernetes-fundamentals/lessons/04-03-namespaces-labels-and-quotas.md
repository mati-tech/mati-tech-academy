---
title: Namespaces, labels and quotas
module: 4
position: 3
minutes: 25
objectives:
  - Organise a cluster with namespaces per team, app or environment
  - Apply consistent labels and annotations
  - Limit resource use with ResourceQuotas and LimitRanges
  - Decide between namespaces and separate clusters
skills: [kubernetes-workloads, kubernetes-operations-security]
sources:
  - title: "Kubernetes documentation: Namespaces"
    url: https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/
  - title: "Kubernetes documentation: Recommended labels"
    url: https://kubernetes.io/docs/concepts/overview/working-with-objects/common-labels/
  - title: "Kubernetes documentation: Resource quotas"
    url: https://kubernetes.io/docs/concepts/policy/resource-quotas/
---

## Why this matters

A cluster shared by several teams turns chaotic fast: names collide, one team's runaway job uses all the memory, nobody knows who owns a Deployment. Namespaces, labels and quotas bring order and fairness, and they're the base for access control (RBAC) and network rules.

## Namespaces

A **namespace** is a scope for names and a unit for policies, permissions and quotas.

```bash
kubectl get namespaces
kubectl create namespace shop-dev
kubectl get pods -n shop-dev
kubectl config set-context --current --namespace=shop-dev
```

Built-in namespaces: `default` (avoid for real work), `kube-system` (cluster components), `kube-public`, `kube-node-lease`.

Common layouts:

- **Per team or application:** `shop`, `payments`, `monitoring`.
- **Per team and environment** in a shared non-production cluster: `shop-dev`, `shop-staging`.
- **Production usually in its own cluster**, separate from dev, for stronger isolation.

Most objects are namespaced (Pods, Deployments, Services, Secrets); some are cluster-wide (Nodes, PersistentVolumes, StorageClasses, ClusterRoles, Namespaces themselves). `kubectl api-resources --namespaced=false` lists the latter.

Namespaces are **not** a security wall by themselves: without RBAC and NetworkPolicies, Pods in different namespaces can still talk to each other.

## Labels and annotations

**Labels** identify and select; use a consistent set:

```yaml
metadata:
  labels:
    app.kubernetes.io/name: shop-api
    app.kubernetes.io/instance: shop-api-prod
    app.kubernetes.io/version: "1.4.0"
    app.kubernetes.io/component: backend
    app.kubernetes.io/part-of: shop
    app.kubernetes.io/managed-by: helm
    team: commerce
```

```bash
kubectl get all -l app.kubernetes.io/part-of=shop
kubectl get pods -l 'team in (commerce,payments)'
kubectl label namespace shop-dev environment=dev
```

**Annotations** hold non-identifying information for people and tools: owner contact, runbook link, Git commit, configuration for controllers (`cert-manager.io/cluster-issuer`).

## ResourceQuotas

A **ResourceQuota** caps what a namespace can use in total:

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: team-quota
  namespace: shop-dev
spec:
  hard:
    requests.cpu: "8"
    requests.memory: 16Gi
    limits.memory: 32Gi
    pods: "50"
    persistentvolumeclaims: "10"
    services.loadbalancers: "1"
```

When a quota on CPU or memory exists, every Pod in the namespace **must** declare those requests/limits, or it's rejected. `kubectl describe resourcequota -n shop-dev` shows usage.

## LimitRanges

A **LimitRange** sets defaults and bounds per container, so Pods without resource settings still get sensible ones:

```yaml
apiVersion: v1
kind: LimitRange
metadata:
  name: defaults
  namespace: shop-dev
spec:
  limits:
    - type: Container
      defaultRequest: { cpu: 100m, memory: 128Mi }
      default: { memory: 256Mi }
      max: { memory: 2Gi }
```

## Namespaces or clusters?

| Separate namespaces | Separate clusters |
| --- | --- |
| Cheaper, simpler to operate | Stronger isolation (security, noisy neighbours, upgrades) |
| Fine for teams in one organisation and non-production | Production vs non-production, regulated data, different customers |

Tools like **vCluster** offer virtual clusters inside a host cluster as a middle ground.

## Common mistakes

- **Everything in `default`.**
- **Inconsistent labels**, so selectors and cost reports miss resources.
- **Quotas without LimitRanges**, causing Pods to be rejected for missing requests.
- **Believing namespaces isolate network traffic** by themselves.

## Try it

1. A team's Pod is rejected with "must specify limits.memory". What's going on and how do you help them?
2. Which labels would you require on every Deployment in your organisation, and why?

Possible answers: 1. The namespace has a ResourceQuota on `limits.memory`, so every container must set a memory limit. Add a LimitRange with defaults (and teach the team to set resources explicitly). 2. For example `app.kubernetes.io/name`, `app.kubernetes.io/part-of`, `app.kubernetes.io/version` and `team`: they let you select an app's resources, see what version runs, find the owner during incidents, and report costs per team. (Admission policies can enforce them.)

## Summary

- Namespaces scope names, permissions, quotas and policies; production usually gets its own cluster.
- Consistent recommended labels make selection, ownership and cost reporting work; annotations hold extra information.
- ResourceQuotas cap a namespace's total use; LimitRanges give per-container defaults and bounds.

## Key terms

- **Namespace:** A scope for names and policies within a cluster.
- **Annotation:** Non-identifying metadata on an object.
- **ResourceQuota:** Limits total resource use in a namespace.
- **LimitRange:** Defaults and limits for containers in a namespace.
- **Cluster-scoped resource:** An object that doesn't belong to a namespace.
