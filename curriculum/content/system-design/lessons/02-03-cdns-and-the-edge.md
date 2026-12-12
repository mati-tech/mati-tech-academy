---
title: CDNs and the edge
module: 2
position: 3
minutes: 25
objectives:
  - Explain how CDNs cache content near users
  - Control caching with HTTP headers and cache keys
  - Serve files from object storage through a CDN securely
  - Use edge features for performance and protection
skills: [system-design-fundamentals]
sources:
  - title: "MDN: HTTP caching"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching
  - title: "Cloudflare Learning: What is a CDN?"
    url: https://www.cloudflare.com/learning/cdn/what-is-a-cdn/
  - title: "Amazon CloudFront: Restricting access to an Amazon S3 origin"
    url: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html
---

## Why this matters

If your servers are in Frankfurt, a user in Kabul or Jakarta waits 100–200 ms for every round trip, and a page needs many. And serving gigabits of images from your own servers is expensive. A **CDN** keeps copies of content in hundreds of locations near users, making pages faster, cutting your bandwidth bill and absorbing traffic spikes and attacks.

## How a CDN works

```text
user in Kabul ─► nearest CDN edge (say, Dubai) ── cached? ── yes ─► response in ~20–40 ms
                                                  └─ no ──► origin (your servers / object storage in Frankfurt), store, respond
```

- **Origin:** your servers or object storage, where content really lives.
- **Edge / PoP:** a CDN location caching content.
- **Cache hit ratio:** share of requests answered by the edge; aim for 90%+ for static assets.

## Telling the CDN (and browsers) what to cache

HTTP headers control caching:

```text
# versioned static assets (file name contains a content hash): cache for a year
Cache-Control: public, max-age=31536000, immutable           # app.3f9c2a.js, logo.81b2.png

# HTML and API responses that can be briefly stale
Cache-Control: public, max-age=0, s-maxage=60, stale-while-revalidate=30

# personal data: never cache in shared caches
Cache-Control: private, no-store
```

- `max-age` for browsers, `s-maxage` for shared caches (CDN).
- `stale-while-revalidate` lets the CDN serve a slightly stale copy while it refreshes in the background.
- **Cache busting:** put a content hash in file names (build tools do this), so a new version is a new URL and you never need to purge.
- **Cache key:** by default the URL. Be careful with query strings (`?utm_source=...` creating thousands of copies) and headers; vary only on what changes the response (`Accept-Encoding`, sometimes language).
- **Purge** (invalidate) specific URLs when content changes without a new name.

Never cache responses with personal data or `Set-Cookie` in a shared cache; misconfiguration has leaked users' account pages to other users.

## Files from object storage

The standard pattern for user uploads (photos, documents, videos):

1. Clients upload **directly to object storage** with a short-lived **pre-signed URL** created by your API (the file doesn't pass through your servers).
2. The bucket is **private**; the CDN reads it with its own identity (origin access control).
3. Public content is served through the CDN; private content uses **signed CDN URLs** or cookies that expire.
4. Workers create thumbnails and video renditions (via a queue) and store them alongside.

## Edge features

Modern CDNs do more than caching:

- **TLS termination** close to users, HTTP/2 and HTTP/3.
- **Compression** (Brotli, gzip) and **image optimisation** (resize, WebP/AVIF per device).
- **DDoS protection and WAF** (web application firewall rules), bot management, rate limiting.
- **Edge compute** (Cloudflare Workers, CloudFront Functions, Fastly Compute): redirects, A/B tests, authentication checks, simple APIs near users.
- **Video streaming:** segmenting into HLS/DASH and caching segments.

## Common mistakes

- **Caching personal pages** in the CDN.
- **Long cache times without versioned file names**, so users see old JavaScript for days.
- **Public buckets** instead of private buckets behind the CDN.
- **Query strings or cookies in the cache key** that destroy the hit ratio.

## Try it

1. Write `Cache-Control` headers for: (a) `main.8a1f3c.css`; (b) a public product list API that can be 60 s stale; (c) `/account/settings`.
2. A school portal's PDFs of timetables are public but change every term. How would you serve them?

Possible answers: 1. (a) `public, max-age=31536000, immutable`; (b) `public, s-maxage=60, max-age=0, stale-while-revalidate=30`; (c) `private, no-store`. 2. Store them in a private bucket served through a CDN; give each new version a new file name (or purge the URLs when updating), with a cache time of a day or more.

## Summary

- CDNs cache content at edges near users, cutting latency, origin load and bandwidth cost.
- Control caching with `Cache-Control` (`max-age`, `s-maxage`, `immutable`, `stale-while-revalidate`, `private/no-store`), versioned file names and clean cache keys.
- Upload directly to private object storage with pre-signed URLs and serve through the CDN, with signed URLs for private content.
- Use edge TLS, compression, image optimisation, WAF and DDoS protection.

## Key terms

- **Origin:** The server or storage holding the original content.
- **Edge / PoP:** A CDN location close to users.
- **Cache-Control:** HTTP header with caching instructions.
- **Cache busting:** Changing file names when content changes.
- **Pre-signed URL:** A time-limited URL granting access to an object.
- **WAF:** Web application firewall.
