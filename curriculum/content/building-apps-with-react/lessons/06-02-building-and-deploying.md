---
title: Building and deploying
module: 6
position: 2
minutes: 30
objectives:
  - Build for production
  - Configure environment variables
  - Deploy a single-page app
skills: [react-app-quality]
sources:
  - title: "Vite: Building for Production"
    url: https://vite.dev/guide/build
  - title: "Vite: Env Variables and Modes"
    url: https://vite.dev/guide/env-and-mode
  - title: "Vite: Deploying a Static Site"
    url: https://vite.dev/guide/static-deploy
---

## Why this matters

An app on your laptop helps nobody. Production builds are optimised and different from the dev server: environment variables, base paths, routing fallbacks, caching and error monitoring all need attention. Most "works locally, broken in production" bugs come from these details.

## Production builds

```text
npm run build        # vite build: bundles, minifies, tree-shakes, hashes file names into dist/
npm run preview      # serve dist/ locally to check the production build
```

The output in `dist/`: `index.html` plus `assets/index-<hash>.js` and `.css`. **Content hashes** in file names let servers cache assets forever (`Cache-Control: public, max-age=31536000, immutable`) while `index.html` is served with `no-cache` so users get new versions immediately.

## Environment variables

Vite exposes variables prefixed with `VITE_` to client code through `import.meta.env`:

```text
# .env.production
VITE_API_URL=https://api.mati-tech.example
VITE_SENTRY_DSN=https://abc@o1.ingest.sentry.io/1

// src/config.ts
export const API_URL = import.meta.env.VITE_API_URL;
```

They're **baked into the bundle at build time** and visible to anyone who opens DevTools. **Never put secrets** (API keys with write access, database passwords) in front-end variables: keep them on a backend or BFF that the front end calls. Build once per environment, or load a small `config.json` at runtime if one build must serve several environments.

## Deploying an SPA

Static hosting works for client-rendered apps: Netlify, Vercel, Cloudflare Pages, GitHub Pages, S3-compatible storage with a CDN, Render static sites, or Nginx. Key settings:

- **SPA fallback**: unknown paths must return `index.html` (lesson 4.1).
- **Base path** if hosted under a subdirectory (`base: "/app/"` in `vite.config.ts`).
- **Caching headers** as above, **HTTPS**, and security headers (CSP, HSTS; see the Secure Coding course).

A minimal Nginx configuration:

```text
server {
  listen 443 ssl http2;
  server_name app.mati-tech.example;
  root /var/www/app/dist;
  location /assets/ { add_header Cache-Control "public, max-age=31536000, immutable"; }
  location / { try_files $uri /index.html; add_header Cache-Control "no-cache"; }
}
```

Or as a Render Blueprint static site:

```text
services:
  - type: web
    runtime: static
    name: academy-frontend
    buildCommand: npm ci && npm run build
    staticPublishPath: dist
    routes:
      - type: rewrite
        source: /*
        destination: /index.html
    envVars:
      - key: VITE_API_URL
        value: https://api.mati-tech.example
```

SSR frameworks need a server runtime (Node container, Vercel, Netlify functions, Cloudflare Workers) instead of plain static hosting.

## CI/CD and monitoring

- CI runs type checks (`tsc --noEmit`), linting, unit and component tests, the build, and ideally end-to-end tests against a preview deployment.
- **Preview deployments** per pull request let reviewers try changes.
- **Error monitoring** (Sentry and similar) with source maps catches errors users hit; **real user monitoring** tracks Core Web Vitals.
- Use **error boundaries** in React to show a fallback UI instead of a blank screen when a component crashes.

## Common mistakes

- **Secrets in `VITE_` variables.**
- **Missing SPA fallback**, so reloads 404.
- **Caching `index.html`** for a long time, so users keep old versions.
- **No error monitoring**, discovering crashes from user complaints.
- **Deploying without running the production build locally** (`preview`).

## Try it

Your React app works locally, but after deployment refreshing `/courses/react` shows a 404 and API calls go to `localhost`. Fix both.

Possible answer: configure the host's SPA rewrite (all routes → `/index.html`, for example the Render rewrite rule or Nginx `try_files`), and set `VITE_API_URL` for the production build (in the hosting platform's build environment or `.env.production`), then rebuild, since Vite variables are inlined at build time.

## Summary

- `vite build` produces hashed, minified assets; cache assets long and `index.html` briefly.
- `VITE_` variables are public and build-time; keep secrets on the server.
- Deploy SPAs to static hosts with fallbacks, base paths and headers; automate checks in CI, use previews, error boundaries and monitoring.

## Key terms

- **Production build:** Optimised output for deployment.
- **Content hash:** A file-name fingerprint that changes when content changes.
- **Environment variable (front end):** Build-time configuration inlined into the bundle.
- **Preview deployment:** A temporary deployment for a pull request.
- **Error boundary:** A component that catches rendering errors in its children.
