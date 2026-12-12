---
title: A static website on object storage with a CDN
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

1. Create a small static website (an `index.html`, a CSS file and an image).
2. Create a **private** bucket with versioning on, and upload the site with the CLI (`sync`).
3. Put a CDN in front of the bucket so the bucket stays private (for AWS: CloudFront with origin access control). Use HTTPS.
4. Set caching headers: long caching for the CSS and image (use versioned file names), short caching for `index.html`. Show the `Cache-Control` headers with `curl -I`.
5. Change `index.html`, upload it again, and show that the new version appears (explain how, given your caching settings). Show the two versions in the bucket.
6. Add a lifecycle rule that deletes old (non-current) versions after 30 days.
7. Show that requesting the bucket's own URL directly is denied.
8. Clean up afterwards, or keep it running if it stays in the free tier, and say which.

## What to hand in

The site's CDN URL (if still running), your commands, `curl -I` outputs, screenshots of versions and the lifecycle rule, the denied direct request, and a short explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Private, versioned bucket uploaded with the CLI | 4 |
| CDN with HTTPS and the bucket kept private | 6 |
| Correct caching headers and update behaviour explained | 5 |
| Lifecycle rule | 2 |
| Direct access denied; clean-up stated | 3 |
