---
title: A two-tier app with Services
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Deploy a frontend and a backend on your local cluster:

1. A backend Deployment (any small HTTP API image, for example `hashicorp/http-echo` or your own) with 3 replicas, readiness probe and labels, and a ClusterIP Service.
2. A frontend Deployment (nginx with a config that proxies `/api` to the backend Service by DNS name, or your own app) with 2 replicas, and a NodePort Service you can open from your browser.
3. Show that requests are spread across backend Pods (for example each echo returns its Pod name).
4. Perform a rolling update of the backend to a new version and show `kubectl rollout status`; then roll back.
5. Break the backend Service on purpose by changing its selector, show what users see and how `endpointslices` reveal the problem, then fix it.
6. Call the backend from a temporary Pod in another namespace using its full DNS name.

## What to hand in

A link to your manifests and a text answer with commands and output for each step and a short explanation of step 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Backend and frontend Deployments with probes and Services | 6 |
| Load spreading demonstrated | 3 |
| Rolling update and rollback | 4 |
| Broken selector diagnosed through endpoints | 4 |
| Cross-namespace DNS | 3 |
