---
title: Deploy through environments safely
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Deploy your signed image to two environments, `staging` and `production`. Use any target you can access: a local Kubernetes cluster (kind/k3d), two Render/Railway/Fly.io services, or a cloud free tier.

1. Create GitHub environments with production protected by a required reviewer and restricted to `main`; scope secrets per environment.
2. Pipeline: build once → deploy the same digest to staging → smoke tests → approval → production → smoke tests → dashboard annotation (or a deployment log entry).
3. Implement one progressive strategy: a canary with automated analysis (Argo Rollouts or Flagger on Kubernetes), or blue-green with an instant switch back, or a feature flag rollout (OpenFeature with a flag provider) to 10% then 100%.
4. Deploy a deliberately broken version and show the strategy limiting impact and rolling back (automatically or with one command).
5. Make the database change from lesson 4.3 (rename a column) using expand and contract across at least two deployments, showing both versions working during the switch.

## What to hand in

A link to the repository and a text answer with screenshots or logs for each step, a diagram of the pipeline and a short reflection on what would fail without each safeguard.

## How it's graded

| Criterion | Points |
| --- | --- |
| Environments with protection and scoped secrets | 4 |
| Promotion of one digest with smoke tests and approval | 6 |
| Progressive strategy implemented | 6 |
| Broken version contained and rolled back | 5 |
| Expand-and-contract migration | 4 |
