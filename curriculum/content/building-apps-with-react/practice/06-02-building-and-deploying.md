---
title: Ship it
kind: homework
submit: [link, text]
points: 10
minutes: 180
---

## Task

1. Configure production environment variables (no secrets in the bundle) and build the app.
2. Deploy it to a static host (Render, Netlify, Cloudflare Pages, GitHub Pages or your own Nginx) with SPA fallback, long-term caching for hashed assets and `no-cache` for `index.html`.
3. Add a CI workflow running type check, lint, tests and build on every pull request, with a preview deployment if your host supports it.
4. Add an error boundary and error monitoring (Sentry free tier or similar).
5. Confirm deep links work after reload.

## What to hand in

The live URL, a link to the repository and a short text describing the setup.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct build and environment configuration | 3 |
| Deployment with fallback and caching | 3 |
| CI workflow | 2 |
| Error boundary and monitoring | 2 |
