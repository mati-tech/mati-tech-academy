---
title: Make an app reliable
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Using an app with separate `/healthz` and `/ready` endpoints (write a tiny one, or use an image such as `registry.k8s.io/e2e-test-images/agnhost` with its `netexec` mode):

1. Add startup, readiness and liveness probes with sensible values and explain each choice.
2. Make readiness fail (for example by a flag or endpoint in your app) and show the Pod leaving the Service endpoints without restarting.
3. Make liveness fail and show the restart count increase.
4. Install metrics-server, measure the app's CPU and memory under light load (`kubectl top`), and set requests and a memory limit from your measurements.
5. Add an HPA (min 2, max 6, 60% CPU), generate load (for example a busybox loop calling the Service), and show it scaling up and back down.
6. Add a PodDisruptionBudget and topology spread constraints, and drain one node to show the effect.

## What to hand in

A link to your manifests and a text answer with the evidence for each step (commands and output) and your reasoning for the probe and resource values.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, justified probe configuration | 5 |
| Readiness vs liveness behaviour demonstrated | 4 |
| Resources set from measurements | 4 |
| HPA scaling up and down | 4 |
| PDB and spreading during a drain | 3 |
