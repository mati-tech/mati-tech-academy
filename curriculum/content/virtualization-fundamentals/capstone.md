---
title: "Capstone: a virtualization platform"
kind: capstone
submit: [link, text]
points: 100
minutes: 2400
---

## The brief

Design, build and operate a small virtualization platform for a realistic organisation (real or fictional): for example, consolidating a school's or small company's servers, a lab platform for a training centre, or a hybrid on-premises and cloud environment. Build it in a home lab, on spare hardware, nested in VMs, or partly in a cloud free tier.

## Requirements

**Assessment and design (20 points)**

- Workload inventory with measured or realistic usage, sizing with growth and N+1, platform choice with costs and licensing, storage and network design (VLANs, bonds), and a diagram.

**Build (30 points)**

- A working platform (at least two hosts or nodes, nested if needed) with templates, automated VM provisioning (scripts, Ansible or Terraform), at least five VMs and one container host with resource limits.

**Operations (25 points)**

- Live migration or HA failover demonstrated; monitoring of key metrics; backups with an immutable copy and a tested restore; a security review of the management plane.

**Cloud comparison (10 points)**

- A cost and risk comparison with running the same workloads in a public cloud, using current prices.

**Report and demo (15 points)**

- A 4–6 page report with runbooks for patching, restore and host failure, and a video demonstration.

## What to hand in

A repository link with automation code, configuration exports and the report, plus a video link and a short text summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Assessment and design | 20 |
| Build | 30 |
| Operations | 25 |
| Cloud comparison | 10 |
| Report and demo | 15 |
