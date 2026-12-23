---
title: Sign and verify firmware updates
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Build a small but complete update security chain in Python (or on a real board with MCUboot if you have one).

1. Create a device PKI: a CA, and certificates for three devices; show that a certificate signed by another key is rejected.
2. Create a signing key for firmware and a manifest format (product, version, size, hash); sign a sample image.
3. Write a device-side verifier that checks signature, product, version (anti-rollback) and image hash, and demonstrate rejection of tampered images, edited manifests and downgrades.
4. Simulate A/B slots: install to the inactive slot, run a "self-test", and roll back automatically if it fails.
5. Write a staged rollout plan for 10,000 devices with health criteria for pausing.

## What to hand in

A repository link and a text answer with outputs and the rollout plan.

## How it's graded

| Criterion | Points |
| --- | --- |
| Working device PKI | 3 |
| Signing and verification with all checks | 5 |
| A/B update with rollback | 4 |
| Rollout plan | 3 |
