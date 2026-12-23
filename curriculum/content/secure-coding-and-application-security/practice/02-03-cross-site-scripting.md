---
title: Fix injection and XSS in a vulnerable app
kind: homework
submit: [link, text]
points: 20
minutes: 240
---

## Task

Run OWASP Juice Shop, DVWA or WebGoat locally (never against systems you don't own), or use a small deliberately vulnerable Flask/FastAPI app you write yourself with a search page, comments and a "ping" tool.

1. Find and demonstrate at least one SQL injection, one stored or reflected XSS and one command injection (in your own app) or equivalent in the training app.
2. Fix each in your own app: parameterised queries, auto-escaping or sanitisation, argument lists or library calls instead of shells.
3. Add a nonce-based Content Security Policy and verify it blocks an injected inline script.
4. Write regression tests for each vulnerability.
5. Explain each root cause in one or two sentences.

## What to hand in

A link to the fixed code with tests, and a text answer with before/after evidence and root causes.

## How it's graded

| Criterion | Points |
| --- | --- |
| Vulnerabilities demonstrated safely | 4 |
| Correct fixes | 7 |
| Working CSP | 3 |
| Regression tests | 4 |
| Root-cause explanations | 2 |
