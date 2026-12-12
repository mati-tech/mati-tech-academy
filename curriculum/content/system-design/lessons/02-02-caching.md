---
title: Caching
module: 2
position: 2
minutes: 35
objectives:
  - Place caches at the right layers and choose cache-aside, read-through or write-through
  - Size caches and choose eviction policies such as LRU and TTL
  - Handle invalidation, stale data and cache stampedes
skills: [system-design-fundamentals]
sources:
  - title: "AWS: Caching best practices"
    url: https://aws.amazon.com/caching/best-practices/
  - title: "Redis documentation: Key eviction"
    url: https://redis.io/docs/latest/develop/reference/eviction/
  - title: "Facebook: Scaling Memcache at Facebook (NSDI 2013)"
    url: https://www.usenix.org/conference/nsdi13/technical-sessions/presentation/nishtala
---

## Why this matters

A cache answers from memory in about a millisecond instead of asking a database that takes 5–50 ms and can only handle so many queries. For read-heavy systems, a good cache can remove most of the database load and cut latency dramatically. It's also the source of some of the most confusing bugs ("why do I still see the old price?"), so it has to be designed carefully.

## Where caches live

- **Browser and app** (HTTP `Cache-Control`, local storage).
- **CDN** (next lesson).
- **Application in-process** cache (fast, but each instance has its own copy).
- **Distributed cache** (Redis, Memcached) shared by all instances.
- **Database** buffer cache and query result caching.

## Patterns

**Cache-aside (lazy loading)**, the most common:

```python
def get_product(product_id):
    key = f"product:{product_id}"
    cached = redis.get(key)
    if cached:
        return json.loads(cached)                       # hit
    product = db.fetch_product(product_id)              # miss: read the source of truth
    redis.set(key, json.dumps(product), ex=300)         # store with a 5-minute TTL
    return product

def update_price(product_id, price):
    db.update_price(product_id, price)
    redis.delete(f"product:{product_id}")               # invalidate; next read reloads
```

- **Read-through:** the cache library loads from the database on a miss (same idea, inside the cache layer).
- **Write-through:** writes go to the cache and database together; reads are always fresh but writes are slower.
- **Write-behind (write-back):** writes go to the cache first and are flushed later; fast, but risks losing data. Rarely right for important data.

## How much does it help?

Real traffic is skewed: a small share of items gets most requests. A small cache holding the hottest items gets a high **hit rate**. A simulation with LRU (least recently used) eviction:

```python
from collections import OrderedDict
import numpy as np

class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.data = capacity, OrderedDict()
        self.hits = self.misses = 0
    def get(self, key):
        if key in self.data:
            self.data.move_to_end(key); self.hits += 1; return True
        self.misses += 1
        self.data[key] = True
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)              # evict the least recently used
        return False

rng = np.random.default_rng(1)
n_items = 100_000
requests = rng.zipf(1.3, 300_000) % n_items           # skewed popularity, like real products or posts

for capacity in (100, 1_000, 10_000):
    cache = LRUCache(capacity)
    for key in requests:
        cache.get(int(key))
    rate = cache.hits / (cache.hits + cache.misses)
    print(f"cache holding {capacity / n_items:5.1%} of items: hit rate {rate:.0%}")
```

```text
cache holding  0.1% of items: hit rate 71%
cache holding  1.0% of items: hit rate 85%
cache holding 10.0% of items: hit rate 92%
```

Caching a small fraction of items serves most requests from memory. Measure the real hit rate in production (Redis `INFO stats` shows `keyspace_hits` and `keyspace_misses`).

## Eviction and expiry

- **TTL (time to live):** entries expire after a time; limits staleness and memory. Add random **jitter** (for example 300 ± 30 s) so many keys don't expire at once.
- **Eviction policy** when memory is full: LRU or LFU (least frequently used) for caches (Redis `allkeys-lru`/`allkeys-lfu`); `noeviction` for data that must not disappear (then it isn't a cache).

## The hard parts

**Invalidation.** "There are only two hard things in computer science: cache invalidation and naming things." Options: delete on write (above), short TTLs, versioned keys (`product:42:v7`), or events from the database (change data capture) that invalidate caches. Decide **how stale** each data type may be: a product description can be minutes old; an account balance must not come from a cache at all.

**Race conditions.** Delete the cache key **after** the database write commits; consider a short delayed second delete for read-modify races.

**Cache stampede (thundering herd).** A hot key expires and thousands of requests hit the database at once. Fixes: a lock so one request reloads while others wait or get the stale value, early refresh before expiry, request coalescing.

**Cold start.** After a cache restart, everything misses; warm critical keys first, and make sure the database survives a full miss rate briefly.

**Failure.** If Redis is down, serve from the database with timeouts and limits, not errors everywhere; the cache shouldn't become a single point of failure.

## Common mistakes

- **Caching data that must be exact** (balances, stock for checkout) without a strategy.
- **No TTL**, so stale data lives forever.
- **All keys expiring at the same moment.**
- **Treating the cache as the database** (data lost on eviction or restart).

## Try it

1. A product page is read 5,000 times a second; prices change a few times a day. Design the caching.
2. A popular news article's cache key expires and the database CPU spikes to 100%. What happened, and how do you prevent it?

Possible answers: 1. Cache-aside in Redis (and the CDN for the HTML or JSON if suitable) with a TTL of a few minutes plus jitter; on a price update, write the database then delete the product key (or publish an invalidation event); checkout re-reads the price from the database. 2. A cache stampede: all requests missed at once and queried the database. Use a lock or single-flight so one request rebuilds the entry, serve the stale value meanwhile, refresh hot keys before expiry, and add jitter to TTLs.

## Summary

- Caches at the client, CDN, app, distributed cache and database layers; cache-aside is the default pattern.
- Skewed traffic means small caches give high hit rates; measure them.
- Use TTLs with jitter, suitable eviction, deliberate invalidation and staleness limits per data type.
- Protect against stampedes, cold starts and cache failures.

## Key terms

- **Hit rate:** The share of requests served from the cache.
- **Cache-aside:** The application reads the cache, and on a miss loads from the database and fills the cache.
- **TTL:** Time to live before an entry expires.
- **LRU / LFU:** Evict least recently / least frequently used entries.
- **Cache invalidation:** Removing or updating stale cache entries.
- **Cache stampede:** Many simultaneous misses overloading the backing store.
