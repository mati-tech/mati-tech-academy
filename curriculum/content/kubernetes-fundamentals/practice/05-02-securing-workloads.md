---
title: Lock down a namespace
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Use the two-tier app from module 2 (or similar) in a namespace `shop`. Use a cluster with a NetworkPolicy-capable CNI (kind with Calico or Cilium, minikube with `--cni=calico`, or k3d/k3s, which enforces policies by default).

1. Label the namespace for `restricted` Pod Security in warn mode, list the warnings, fix the manifests (securityContext, non-root image, dropped capabilities, read-only filesystem), then switch to enforce.
2. Create a ServiceAccount per app with `automountServiceAccountToken: false`.
3. Create a Role and RoleBinding that lets a `developers` group deploy in `shop` but not read Secrets; prove it with `kubectl auth can-i --as ... --as-group ...`.
4. Apply default-deny NetworkPolicies, then allow DNS, frontend → backend on its port only, and ingress to the frontend. Show that a test Pod in another namespace can no longer reach the backend, while the app still works.
5. Scan your images with Trivy and fix or justify any high or critical findings.
6. Install Kyverno (or use a ValidatingAdmissionPolicy) to reject images with the `latest` tag, and show a rejected Pod.

## What to hand in

A link to your manifests and a text answer with the evidence for each step and a short explanation of which attack each control blocks.

## How it's graded

| Criterion | Points |
| --- | --- |
| Restricted Pod Security enforced with fixed manifests | 6 |
| Service accounts and least-privilege RBAC proven | 5 |
| NetworkPolicies: default deny plus correct allows, tested | 7 |
| Image scanning handled | 3 |
| Admission policy rejecting latest | 2 |
| Explanation of threats addressed | 2 |
