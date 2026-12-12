---
title: Package your app for every environment
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

1. Turn your two-tier app's manifests into a **Kustomize** base with `dev` and `prod` overlays: different namespaces, replica counts, image tags, resource values and a `configMapGenerator` with different settings. Show `kubectl kustomize` output differences.
2. Create a **Helm chart** for the backend with values for image, replicas, resources, probes and an optional HPA (`autoscaling.enabled`), plus a checksum annotation for its ConfigMap. Run `helm lint` and `helm template`.
3. Install the chart, upgrade it with a changed value, show `helm history`, then roll back.
4. Install a third-party chart (for example `kube-prometheus-stack` or `cert-manager`) with a pinned version and a minimal values file; explain each value you set.
5. Write a short comparison: when would you use Helm and when Kustomize for your own projects?

## What to hand in

A link to a repository with the Kustomize structure, the chart and values files, and a text answer with the outputs from steps 1–4 and your comparison.

## How it's graded

| Criterion | Points |
| --- | --- |
| Kustomize base and overlays with meaningful differences | 6 |
| Working Helm chart with values, conditional HPA and checksum | 6 |
| Upgrade, history and rollback | 3 |
| Third-party chart pinned and configured deliberately | 3 |
| Thoughtful comparison | 2 |
