---
title: Secrets and crypto clean-up
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Take a project of yours (or a provided sample repository with planted problems):

1. Run Gitleaks or TruffleHog over the full history and list findings, separating real secrets from false positives.
2. Move all secrets to environment variables or a secret store, add `.env` to `.gitignore` with an `.env.example`, and add a pre-commit hook and CI step for secret scanning.
3. Find any weak cryptography (MD5/SHA-1 for security, ECB, `random` for tokens, disabled TLS verification) and replace it with correct alternatives.
4. Encrypt one sensitive field with AES-GCM (or Fernet) using a key loaded from the environment, with associated data, and test tamper detection.
5. Describe your rotation plan for each secret.

## What to hand in

A link to the cleaned repository (with real secrets rotated, never published) and a text answer with findings and changes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Scan and triage | 3 |
| Secrets externalised with scanning in CI | 4 |
| Weak crypto replaced | 4 |
| Field encryption with tests | 3 |
| Rotation plan | 1 |
