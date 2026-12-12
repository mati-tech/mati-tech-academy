---
title: Deployments, rolling updates and rollbacks
module: 2
position: 1
minutes: 35
objectives:
  - Run replicated applications with Deployments and explain ReplicaSets
  - Configure rolling update strategy with maxSurge and maxUnavailable
  - Update images, watch rollouts and roll back
  - Keep availability during disruptions with PodDisruptionBudgets
skills: [kubernetes-workloads]
sources:
  - title: "Kubernetes documentation: Deployments"
    url: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
  - title: "Kubernetes documentation: Specifying a Disruption Budget"
    url: https://kubernetes.io/docs/tasks/run-application/configure-pdb/
---

## Why this matters

Users expect services to stay up while you release new versions several times a week. A **Deployment** keeps the right number of identical Pods running, replaces them gradually during updates, and lets you go back to the previous version in seconds if something is wrong.

## A Deployment

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  labels: { app: web }
spec:
  replicas: 3
  revisionHistoryLimit: 5
  selector:
    matchLabels: { app: web }          # must match the template's labels
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1                      # at most 1 extra Pod during the update
      maxUnavailable: 0                # never fewer than 3 ready Pods
  template:
    metadata:
      labels: { app: web }
    spec:
      containers:
        - name: web
          image: nginx:1.26
          ports: [{ containerPort: 80 }]
          readinessProbe:
            httpGet: { path: /, port: 80 }
```

```bash
kubectl apply -f deployment.yaml
kubectl get deploy,rs,pods -l app=web
```

The Deployment creates a **ReplicaSet**, which creates the Pods (names like `web-6d4c8b7f9-x2k4p`). Delete a Pod and the ReplicaSet creates a replacement immediately. Scale with `replicas` in the file (or `kubectl scale deploy web --replicas=5` for a quick test).

## Rolling updates

Change the Pod **template** (image, environment, resources) and apply. The Deployment creates a **new ReplicaSet** and shifts Pods over step by step, respecting `maxSurge` and `maxUnavailable`, and waiting for new Pods to become **ready** (readiness probe) before removing old ones.

```bash
# edit image: nginx:1.27 in the file, then
kubectl apply -f deployment.yaml
kubectl rollout status deploy/web          # waits and reports progress
kubectl rollout history deploy/web
```

Changing only `replicas` doesn't create a new revision; changing the template does.

**Strategy choices:**

- `maxUnavailable: 0, maxSurge: 1`: safest, needs room for one extra Pod.
- `maxUnavailable: 25%, maxSurge: 25%` (the default): faster.
- `type: Recreate`: stop all old Pods, then start new ones (downtime); only when two versions can't run together.

Add a note to each revision so history is readable:

```yaml
metadata:
  annotations:
    kubernetes.io/change-cause: "Upgrade nginx to 1.27"
```

## Rollbacks

If a new version fails its readiness probe, the rollout **stops** with old Pods still serving (with `maxUnavailable: 0`). Roll back:

```bash
kubectl rollout undo deploy/web                  # to the previous revision
kubectl rollout undo deploy/web --to-revision=3
kubectl rollout pause deploy/web                 # pause mid-way (canary-style check), then resume
kubectl rollout restart deploy/web               # restart all Pods (for example after a ConfigMap change)
```

In a GitOps setup (module 6), roll back by reverting the commit, so Git stays the truth.

`progressDeadlineSeconds` (600 by default) marks a rollout as failed if it makes no progress, which CI/CD tools can detect.

## Keeping capacity during maintenance

When nodes are drained for upgrades (`kubectl drain node-2`), Pods are evicted. A **PodDisruptionBudget** stops too many going at once:

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web
spec:
  minAvailable: 2
  selector:
    matchLabels: { app: web }
```

## Beyond rolling updates

**Blue-green** (run the new version alongside, switch traffic at once) and **canary** (send a small percentage of traffic to the new version first) need extra tools: Argo Rollouts, Flagger, or a service mesh or Gateway API traffic splitting.

## Common mistakes

- **Selector labels that don't match the template**, rejected by the API (and selectors can't be changed later).
- **No readiness probe**, so broken Pods receive traffic and rollouts never stop.
- **Reusing the same image tag** (`:latest`), so `apply` sees no change and nothing rolls out.
- **Rolling back with kubectl while Git still says the new version**, so the next sync re-breaks it.

## Try it

1. A Deployment has `replicas: 4`, `maxSurge: 1`, `maxUnavailable: 1`. What's the maximum and minimum number of Pods during an update?
2. After an update, new Pods show `0/1 READY` and the rollout is stuck. Users are fine. Why are they fine, and what do you do?

Possible answers: 1. Maximum 5 Pods (4 + 1 surge); minimum 3 available (4 − 1). 2. The old ReplicaSet's Pods are still running and ready, because the rollout won't remove more old Pods until new ones are ready. Investigate the new Pods (`describe`, `logs`), then `kubectl rollout undo deploy/web` (or revert the commit) and fix the version.

## Summary

- Deployments manage ReplicaSets, which keep N identical Pods running.
- Changing the Pod template triggers a rolling update controlled by maxSurge/maxUnavailable and readiness.
- Watch with `rollout status`, inspect `rollout history`, recover with `rollout undo` or a Git revert.
- PodDisruptionBudgets protect capacity during maintenance; canary and blue-green need additional tools.

## Key terms

- **Deployment:** A controller for stateless, replicated applications with rolling updates.
- **ReplicaSet:** Keeps a set number of identical Pods running.
- **Rolling update:** Gradually replacing old Pods with new ones.
- **maxSurge / maxUnavailable:** Limits on extra and missing Pods during an update.
- **Rollback:** Returning to a previous revision.
- **PodDisruptionBudget:** A limit on voluntary disruptions to a set of Pods.
