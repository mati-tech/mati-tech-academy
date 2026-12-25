---
title: Caching
module: 4
position: 1
minutes: 35
objectives:
  - Choose what and where to cache
  - Measure hit ratios and their effect
  - Handle invalidation and stampedes
skills: [performance-tuning-capacity]
sources:
  - title: "AWS: Caching best practices"
    url: https://aws.amazon.com/caching/best-practices/
  - title: "MDN: HTTP caching"
    url: https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching
  - title: "Vattani, Chierichetti and Lowenstein (2015): Optimal probabilistic cache stampede prevention"
    url: https://www.vldb.org/pvldb/vol8/p886-vattani.pdf
---

## Why this matters

Caching is the most powerful performance tool there is: serving a result from memory takes microseconds instead of the milliseconds of a database query or the hundreds of milliseconds of a remote call. Almost every fast system relies on caches at many levels: CPU caches, browser caches, CDNs, application caches like Redis or Memcached, database buffer pools. But caches add complexity: stale data, invalidation bugs, and the "thundering herd" when a popular entry expires.

## Where to cache

| Layer | Examples | Good for |
|---|---|---|
| Browser / client | HTTP `Cache-Control`, service workers | Static assets, per-user data |
| CDN / edge | Cloudflare, Akamai, CloudFront | Static and cacheable public content near users |
| Reverse proxy | Varnish, NGINX | Shared HTTP responses |
| Application (in-process) | LRU dictionaries, Caffeine | Hot, small, read-mostly data; no network hop |
| Distributed cache | Redis, Memcached | Shared across instances; sessions, computed results |
| Database | Buffer pool, materialised views | Hot pages, precomputed aggregates |

## Hit ratio and its effect

Real access patterns are skewed: a few items are very popular (often close to a **Zipf** distribution). So a small cache can serve a large share of requests:

```python
import random, collections, itertools
random.seed(2)
N_ITEMS, REQUESTS = 100_000, 300_000
weights = [1 / (r ** 0.9) for r in range(1, N_ITEMS + 1)]               # Zipf-like popularity
cum = list(itertools.accumulate(weights))
requests = random.choices(range(N_ITEMS), cum_weights=cum, k=REQUESTS)

def lru_hit_ratio(capacity):
    cache, hits = collections.OrderedDict(), 0
    for k in requests:
        if k in cache: hits += 1; cache.move_to_end(k)
        else:
            cache[k] = True
            if len(cache) > capacity: cache.popitem(last=False)
    return hits / REQUESTS

hit_ms, miss_ms = 0.5, 40.0                                               # cache hit vs database query
print(f"{'cache size':>10} {'% of items':>10} {'hit ratio':>10} {'mean latency':>13}")
for cap in (100, 1_000, 5_000, 20_000):
    h = lru_hit_ratio(cap)
    print(f"{cap:10,} {cap / N_ITEMS:10.1%} {h:10.1%} {h * hit_ms + (1 - h) * miss_ms:10.1f} ms")
```

```text
cache size % of items  hit ratio  mean latency
       100       0.1%      15.5%       33.9 ms
     1,000       1.0%      34.1%       26.5 ms
     5,000       5.0%      51.3%       19.7 ms
    20,000      20.0%      69.1%       12.7 ms
```

Caching 1% of the items serves a third of requests, and 5% serves half. Going from a 51% to a 69% hit ratio cuts mean latency from about 20 ms to 13 ms and the share of requests reaching the database from 49% to 31%: misses dominate the average, so every extra point of hit ratio matters. Measure hit ratio, miss latency and eviction rates in production, not just in theory.

## Freshness and invalidation

- **TTL (time to live)**: simple; accept staleness up to the TTL.
- **Write-through / write-behind**: update the cache when writing the database.
- **Cache-aside**: read from cache, on miss load from the database and populate; on write, update the database and **delete** the cache entry (deleting is safer than updating against races).
- **Versioned keys**: include a version or content hash in the key (`product:42:v17`, asset file names with hashes) so new data uses new keys.
- Never cache data a user must not see under a shared key (personalised or authorised content).

## Stampedes and other failure modes

When a hot entry expires, hundreds of concurrent requests miss and all query the database at once: a **cache stampede** (thundering herd), which can take the database down. Mitigations: **request coalescing** (one request recomputes, others wait for it; "single flight"), **early probabilistic refresh** before expiry, **stale-while-revalidate** (serve the old value while refreshing in the background), and TTL **jitter** so many keys don't expire together. Also plan for cache **failures**: if Redis goes down, can the database survive the full load, or do you need rate limiting and degraded modes?

## Common mistakes

- **Caching without measuring** hit ratio and impact.
- **Unbounded caches** growing until memory runs out.
- **Synchronised expiry** causing stampedes.
- **Stale or leaked data** from wrong keys or missing invalidation.
- **Assuming the cache is always there** and overloading the database when it isn't.

## Try it

A product page calls a pricing service (60 ms) on every view; prices change a few times a day; there are 200,000 products but 2,000 account for 80% of views. Design the caching.

Possible answer: cache-aside in a distributed cache (Redis) keyed by product ID and currency, holding the price with a TTL of a few minutes plus jitter; invalidate on price change events from the pricing service (delete keys); size the cache to hold at least the hot 2,000–10,000 products; use request coalescing or stale-while-revalidate for hot items; monitor hit ratio and pricing-service load; ensure the pricing service can handle the load if the cache is cold (warm the cache on deploy).

## Summary

- Cache at the right layer (client, CDN, proxy, application, distributed, database); skewed popularity makes small caches effective.
- Hit ratio drives latency and backend load; measure it along with miss latency and evictions.
- Manage freshness (TTL, cache-aside with deletion, versioned keys) and failure modes (stampedes, cache outages).

## Key terms

- **Hit ratio:** Share of requests served from cache.
- **LRU:** Least recently used eviction.
- **TTL:** Time to live for cached entries.
- **Cache-aside:** Application-managed caching around a data store.
- **Cache stampede:** Many concurrent misses overwhelming the backend.
- **Stale-while-revalidate:** Serving stale data while refreshing in the background.
