---
title: "Case study: a URL shortener"
module: 6
position: 1
minutes: 35
objectives:
  - Apply the full design process to a complete system
  - Choose an ID generation scheme and data store with justification
  - Scale reads with caching and handle abuse and analytics
skills: [system-design-fundamentals, scalable-data-design]
sources:
  - title: "The System Design Primer: Design Pastebin.com (or Bit.ly)"
    url: https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/pastebin/README.md
  - title: "MDN: HTTP redirections"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Redirections
---

## Why this matters

A URL shortener (like bit.ly) is small enough to design completely in one sitting, yet it touches estimation, ID generation, storage, caching, redirects, analytics and abuse. It's a classic interview question and a good template for your own designs.

## 1. Requirements

**Functional:** create a short link for a long URL (optionally with a custom alias and expiry); visiting the short link redirects to the long URL; owners see click counts.

**Non-functional:** 100 million new links per month; redirects must be fast (p99 < 50 ms at the server) and highly available (99.99%); links must not be guessable in sequence; links never change once created; analytics can lag by minutes.

## 2. Estimates

```python
DAY, MONTH = 86_400, 30 * 86_400
new_links_per_month = 100_000_000
reads_per_write = 100
bytes_per_link = 500                     # long URL, short code, owner, timestamps, indexes
years = 5

writes_per_s = new_links_per_month / MONTH
reads_per_s = writes_per_s * reads_per_write
total_links = new_links_per_month * 12 * years
print(f"writes: {writes_per_s:,.0f}/s   reads: {reads_per_s:,.0f}/s average (peak maybe 3x)")
print(f"links after {years} years: {total_links / 1e9:.0f} billion, storage ≈ {total_links * bytes_per_link / 1e12:.1f} TB")

alphabet = 62                            # a-z, A-Z, 0-9
for length in (6, 7, 8):
    print(f"code length {length}: {alphabet ** length:.2e} possible codes")
```

```text
writes: 39/s   reads: 3,858/s average (peak maybe 3x)
links after 5 years: 6 billion, storage ≈ 3.0 TB
code length 6: 5.68e+10 possible codes
code length 7: 3.52e+12 possible codes
code length 8: 2.18e+14 possible codes
```

Seven base62 characters (3.5 trillion codes) are plenty for 6 billion links. The workload is **read-heavy** (about 4,000 redirects per second on average), storage is modest (a few TB).

## 3. API and data model

```text
POST /v1/links       { "url": "https://...", "alias": "exam-results", "expires_at": null }
                     → 201 { "code": "aZ3k9Qx", "short_url": "https://mt.link/aZ3k9Qx" }
GET  /{code}         → 301/302 Location: https://...
GET  /v1/links/{code}/stats → { "clicks": 1043, "by_day": [...] }
```

Table `links(code PK, long_url, owner_id, created_at, expires_at)`; key-value access by `code`, so either PostgreSQL (with replicas, partitioned later) or a key-value store like DynamoDB/Cassandra fits. A relational database is fine for years at this size; a key-value store makes horizontal scale trivial.

## 4. Generating codes

| Approach | Pros | Cons |
| --- | --- | --- |
| Hash the URL (MD5/SHA) and take 7 characters | Same URL → same code | Collisions must be checked; reveals duplicates |
| Random 7 characters, insert, retry on conflict | Simple, unguessable | Rare retries; needs a unique constraint |
| Counter (database sequence or ID service) encoded in base62 | No collisions, short | Sequential = guessable; counter is a coordination point (use ranges per server, or scramble the number) |

A good choice: **random codes** with a unique constraint (collisions are extremely rare at 6 billion of 3.5 trillion), or **ID ranges** handed to each server (server A gets 1–1,000,000) encoded and lightly scrambled. Custom aliases go through the same unique constraint; reserve words like `admin` and `api`.

## 5. High-level design

```text
browser ─► DNS ─► CDN/edge (can cache popular redirects briefly) ─► load balancer ─► redirect service (stateless, many)
                                                                                       │ Redis cache (hot codes)
                                                                                       │ links DB (primary + replicas)
                                                                                       └─► click events ─► queue/stream ─► analytics workers ─► ClickHouse
API (create links, stats) ─► same DB (primary for writes)
```

- **Redirect path:** cache → replica → (rare) primary; the hot 1% of links serve most traffic (lesson 2.2).
- **301 vs 302:** a 301 (permanent) is cached by browsers and saves load, but you lose click counting and can't change it; most shorteners use **302** (or 301 with short cache headers).
- **Analytics** asynchronous: the redirect service emits an event and responds immediately; workers aggregate clicks.

## 6. Bottlenecks and failures

- **Viral link:** a hot key; served from cache and CDN; the cache absorbs millions of hits.
- **Cache or DB replica failure:** multiple replicas and cache nodes; redirects continue from the database with timeouts.
- **Region failure:** for 99.99%, replicate links to a second region (links are immutable, so asynchronous replication is easy and conflict-free) with DNS failover.
- **Abuse:** phishing and malware links. Check URLs against threat-intelligence lists (for example Google Safe Browsing) on creation and periodically, rate-limit creation per user and IP, require accounts for bulk use, and show an interstitial warning for suspicious links.
- **Expiry:** a background job removes expired links (and cache entries).

## 7. Trade-offs to state

Random codes vs counters; 301 vs 302; SQL vs key-value; how stale analytics may be; cost of multi-region versus the availability target.

## Common mistakes

- **Sequential codes**, letting anyone enumerate all links.
- **Counting clicks synchronously** in the redirect path, slowing every redirect.
- **Ignoring abuse**, until the domain is blocked as a phishing source.
- **No estimate**, then proposing a 50-node cluster for 40 writes per second.

## Try it

1. How would you support "same long URL from the same user returns the existing short link"?
2. What changes if links must be editable (the owner can change the destination)?

Possible answers: 1. Add a unique index on (owner_id, hash of long_url) and look it up before creating; return the existing code if found. 2. Links are no longer immutable: use 302 redirects only, invalidate the cache (and CDN) on edit, keep an audit history of changes, and re-run abuse checks on the new destination.

## Summary

- Requirements and estimates showed a read-heavy, modest-storage system.
- Codes: random or range-based IDs in base62, unguessable, with a unique constraint.
- Redirects served from cache and replicas, analytics through a queue, abuse checks and rate limits on creation.
- State the trade-offs: 301 vs 302, storage choice, consistency and availability targets.

## Key terms

- **Base62:** Encoding numbers with 62 characters (letters and digits).
- **Hot key:** A single key receiving huge traffic.
- **301 / 302:** Permanent / temporary HTTP redirects.
- **Interstitial:** A warning page shown before redirecting.
