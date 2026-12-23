---
title: Safe URL fetching and file uploads
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Add two features to a small web app, securely:

1. **Link preview**: given a URL, fetch the page title. Allow only http/https, resolve and reject non-public IPv4/IPv6 addresses (including mapped and alternative notations), connect to the validated IP, disable redirects (or re-check each hop), and limit size and time. Write tests with malicious URLs.
2. **Avatar upload**: limit size, validate by decoding the image (Pillow) and re-encoding to PNG, generate a random name, store outside the web root (or in object storage), and serve with safe headers.
3. **Export download**: serve files by ID only, or prove path traversal is impossible with tests.

## What to hand in

A link to the code and tests, and a text answer explaining each defence.

## How it's graded

| Criterion | Points |
| --- | --- |
| SSRF defences with tests | 6 |
| Safe upload handling | 5 |
| Traversal-proof downloads | 2 |
| Explanations | 2 |
