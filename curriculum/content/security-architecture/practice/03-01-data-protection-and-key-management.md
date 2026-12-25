---
title: Envelope encryption service
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Build on the lesson 3.1 example to create a small encryption service in Python:

1. Per-tenant KEKs held in a toy KMS (or a real one such as HashiCorp Vault's transit engine running locally), per-record DEKs, AES-GCM with associated data binding tenant and record IDs.
2. Access policy per key (which callers may unwrap), with an audit log.
3. KEK rotation: create a new KEK version and re-wrap existing DEKs without re-encrypting data; old versions can still decrypt until re-wrapped.
4. Crypto-shredding: deleting a tenant's KEK makes its data unrecoverable; show it.
5. Tests for success cases and failures (wrong caller, swapped record, deleted key).
6. A short design note: what this protects against and what it doesn't.

## What to hand in

A link to your code with tests, and the design note.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct envelope encryption with AAD | 5 |
| Access policy and audit | 3 |
| Rotation and crypto-shredding | 4 |
| Tests and honest design note | 3 |
