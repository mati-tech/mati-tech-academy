---
title: Hash tables
module: 2
position: 3
minutes: 40
objectives:
  - Explain hashing and collisions
  - Implement a hash table with resizing
  - Use sets and dictionaries effectively
skills: [data-structure-implementation, algorithm-analysis]
sources:
  - title: "Raymond Hettinger: Modern Python dictionaries (PyCon 2017)"
    url: https://www.youtube.com/watch?v=npw4s1QTmPg
  - title: "CPython source: dictobject.c"
    url: https://github.com/python/cpython/blob/main/Objects/dictobject.c
  - title: "Crosby and Wallach (2003): Denial of service via algorithmic complexity attacks"
    url: https://www.usenix.org/conference/12th-usenix-security-symposium/denial-service-algorithmic-complexity-attacks
---

## Why this matters

Hash tables give average O(1) lookup, insertion and deletion by key, which is why they're the workhorse of practical programming: Python's `dict` and `set`, database hash indexes and joins, caches, compilers' symbol tables, deduplication, counting word frequencies, routing tables. Many "make this faster" fixes are simply "use a dictionary instead of searching a list". Understanding how they work also explains their pitfalls: unhashable keys, worst-case slowdowns and memory use.

## How hashing works

1. A **hash function** maps a key to an integer; good functions spread keys uniformly.
2. The integer, taken modulo the table size, gives a **bucket**.
3. **Collisions** (different keys, same bucket) are handled by **chaining** (each bucket holds a small list) or **open addressing** (probe for another empty slot; Python uses this).
4. The **load factor** (items / buckets) is kept low by **resizing** (typically doubling and rehashing), so buckets stay short and operations stay O(1) on average, amortised.

```python
class HashTable:
    def __init__(self, hash_fn=hash):
        self.buckets = [[] for _ in range(8)]; self.size = 0; self.h = hash_fn; self.probes = 0
    def _bucket(self, key): return self.buckets[self.h(key) % len(self.buckets)]
    def put(self, key, value):
        b = self._bucket(key)
        for i, (k, _) in enumerate(b):
            self.probes += 1
            if k == key: b[i] = (key, value); return
        b.append((key, value)); self.size += 1
        if self.size / len(self.buckets) > 0.75: self._resize()
    def get(self, key):
        for k, v in self._bucket(key):
            self.probes += 1
            if k == key: return v
        raise KeyError(key)
    def _resize(self):
        old = [kv for b in self.buckets for kv in b]
        self.buckets = [[] for _ in range(2 * len(self.buckets))]
        for k, v in old: self._bucket(k).append((k, v))

words = [f"user{i}" for i in range(20_000)]
for name, fn in [("good hash (Python's)", hash), ("bad hash: length of key", len)]:
    t = HashTable(fn)
    for i, w in enumerate(words): t.put(w, i)
    t.probes = 0
    for i, w in enumerate(words[:2000]): assert t.get(w) == i
    chains = [len(b) for b in t.buckets]
    print(f"{name:26} buckets {len(t.buckets):6}  load {t.size / len(t.buckets):.2f}  longest chain {max(chains):6}  "
          f"avg comparisons per lookup {t.probes / 2000:8.1f}")
```

```text
good hash (Python's)       buckets  32768  load 0.61  longest chain      6  avg comparisons per lookup      1.0
bad hash: length of key    buckets  32768  load 0.61  longest chain  10000  avg comparisons per lookup    455.1
```

With a good hash, chains stay tiny (about one comparison per lookup) at 20,000 keys. With a terrible hash (key length), almost all keys land in a handful of buckets, so lookups degrade into long list scans: O(n). The same degradation can be forced deliberately: **hash-flooding attacks** sent web servers keys that all collide, which is why Python, Rust and others randomise string hashing per process (SipHash).

## Using dictionaries and sets well

- **Keys must be hashable and immutable** (strings, numbers, tuples of hashables); lists and dicts can't be keys. If you define `__eq__` on a class, define a consistent `__hash__`.
- **Common patterns**: counting (`collections.Counter`), grouping (`defaultdict(list)`), deduplication (`set`), memoisation (lesson 3.3), indexing records by ID, two-sum style lookups.
- **Ordering**: Python dicts preserve insertion order (since 3.7) but sets don't.
- **Memory**: hash tables trade memory for speed (empty slots, stored hashes).
- **Not for ordered queries**: "all keys between A and C" or "the smallest key" need sorted structures or trees (module 4).

## Common mistakes

- **Searching lists** (`in list`) where a set or dict would be O(1).
- **Mutable or unhashable keys.**
- **Inconsistent `__eq__` and `__hash__`.**
- **Relying on set order.**
- **Expecting worst-case O(1)**: it's average-case, under a good hash.

## Try it

Given a list of numbers and a target, find two that sum to the target in O(n) time.

Possible answer: scan the list once, keeping a dict from value to index of numbers seen so far; for each number x, check whether `target − x` is in the dict (O(1) average); if so, return the pair; otherwise store x. This replaces the O(n²) check of all pairs with one pass.

## Summary

- Hash tables map keys to buckets with a hash function, handling collisions by chaining or open addressing, and resize to keep the load factor low.
- Average O(1) operations depend on good hashing; bad or adversarial hashing degrades to O(n), hence randomised hashes.
- Use dicts and sets for lookup, counting, grouping and deduplication, with hashable keys, and use sorted structures for ordered queries.

## Key terms

- **Hash function:** Maps keys to integers.
- **Bucket:** A slot in a hash table.
- **Collision:** Two keys mapping to the same bucket.
- **Load factor:** Items divided by buckets.
- **Open addressing / chaining:** Collision strategies.
- **Hash flooding:** An attack sending colliding keys.
