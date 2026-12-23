---
title: Reverse proxy with TLS and failure drills
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

Put nginx (or HAProxy) in front of two small application instances.

1. Configure HTTP→HTTPS redirect, TLS with a certificate from an internal CA you create (or Let's Encrypt on a real domain), the full chain, HSTS and correct `X-Forwarded-*` headers.
2. Add a custom log format with upstream address, upstream response time and request time.
3. Produce and explain each of these from the logs and client output: a 502 (stop one back end), a 504 (make one endpoint sleep longer than the read timeout), a 413 (upload a large file), a certificate name mismatch, and an expired certificate.
4. Show that `nginx -t` catches a syntax error before reload.

## What to hand in

A repository link with configs (no private keys) and a text answer with client output, log lines and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct TLS and proxy configuration | 5 |
| Useful log format | 2 |
| Five failures reproduced and explained | 6 |
| Safe reload practice | 2 |
