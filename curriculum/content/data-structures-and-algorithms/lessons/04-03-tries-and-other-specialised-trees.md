---
title: Tries and other specialised trees
module: 4
position: 3
minutes: 35
objectives:
  - Implement a trie
  - Describe segment trees and union–find
  - Choose specialised structures
skills: [data-structure-implementation]
sources:
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (tries)"
    url: https://algs4.cs.princeton.edu/52trie/
  - title: "Tarjan (1975): Efficiency of a good but not linear set union algorithm"
    url: https://dl.acm.org/doi/10.1145/321879.321884
  - title: "CP-Algorithms: Segment tree"
    url: https://cp-algorithms.com/data_structures/segment_tree.html
---

## Why this matters

General-purpose structures handle most needs, but some problems have specialised structures that are dramatically better. **Tries** power autocomplete, spell checkers and IP routing tables (longest prefix match). **Union–find** tracks connected groups (network connectivity, image regions, Kruskal's spanning tree algorithm) in nearly constant time per operation. **Segment trees** and **Fenwick trees** answer range sums or minimums over changing arrays in O(log n). Knowing they exist saves you from slow, complicated workarounds.

## Tries (prefix trees)

A trie stores strings character by character along paths from the root; words sharing a prefix share nodes. Lookup and insertion cost O(L) for a word of length L, independent of how many words are stored, and all words with a given prefix sit under one node.

```python
import random, string

class Trie:
    def __init__(self): self.root = {}; self.nodes = 1
    def insert(self, word, weight=1):
        node = self.root
        for ch in word:
            if ch not in node: node[ch] = {}; self.nodes += 1
            node = node[ch]
        node["$"] = node.get("$", 0) + weight          # end-of-word marker with a popularity count
    def complete(self, prefix, k=5):
        node = self.root
        for ch in prefix:
            if ch not in node: return []
            node = node[ch]
        out, stack = [], [(node, prefix)]
        while stack:                                    # collect all words under the prefix
            n, s = stack.pop()
            for ch, child in n.items():
                if ch == "$": out.append((child, s))
                else: stack.append((child, s + ch))
        return [w for _, w in sorted(out, key=lambda x: (-x[0], x[1]))[:k]]

queries = {"python tutorial": 950, "python list": 700, "python dict": 640, "pycharm": 300, "pyramid": 120,
           "pytest fixtures": 260, "pandas groupby": 800, "postgres index": 410, "python": 1200}
t = Trie()
for q, w in queries.items(): t.insert(q, w)
print("autocomplete 'py':", t.complete("py"))
print("autocomplete 'python d':", t.complete("python d"))
random.seed(7)
words = ["".join(random.choices(string.ascii_lowercase[:6], k=random.randint(3, 8))) for _ in range(20_000)]
t2 = Trie(); [t2.insert(w) for w in words]
print(f"{len(set(words)):,} distinct words, {sum(map(len, set(words))):,} characters, trie nodes {t2.nodes:,} (shared prefixes)")

# union-find with path compression and union by size
parent, size = list(range(10)), [1] * 10
def find(x):
    while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]   # path halving
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb: return False
    if size[ra] < size[rb]: ra, rb = rb, ra
    parent[rb] = ra; size[ra] += size[rb]; return True
for a, b in [(0, 1), (1, 2), (3, 4), (5, 6), (6, 7), (7, 5), (8, 9), (2, 4)]:
    merged = union(a, b)
    print(f"link {a}-{b}: {'merged groups' if merged else 'already connected (this link would form a cycle)'}")
print("groups:", sorted({tuple(i for i in range(10) if find(i) == find(r)) for r in range(10)}))
```

```text
autocomplete 'py': ['python', 'python tutorial', 'python list', 'python dict', 'pycharm']
autocomplete 'python d': ['python dict']
13,905 distinct words, 87,560 characters, trie nodes 26,797 (shared prefixes)
link 0-1: merged groups
link 1-2: merged groups
link 3-4: merged groups
link 5-6: merged groups
link 6-7: merged groups
link 7-5: already connected (this link would form a cycle)
link 8-9: merged groups
link 2-4: merged groups
groups: [(0, 1, 2, 3, 4), (5, 6, 7), (8, 9)]
```

The trie returns the most popular completions for any prefix by walking only the relevant subtree, and shared prefixes keep the node count well below the total number of characters. Union–find merges groups and instantly detects when a new link would connect already-connected nodes (a cycle), which is exactly what Kruskal's algorithm needs (lesson 5.3).

## Other specialised structures

| Structure | Supports | Typical use |
|---|---|---|
| **Segment tree / Fenwick tree** | Range sums, minimums or maximums with point updates, O(log n) | Analytics over changing arrays, competitive programming |
| **Union–find (disjoint sets)** | Merge groups, test same group, nearly O(1) amortised | Connectivity, clustering, Kruskal |
| **Radix tree / Patricia trie** | Compressed tries | IP routing, key-value stores |
| **Bloom filter** | Probabilistic "maybe in set / definitely not" with tiny memory | Databases avoiding disk reads, caches, spam filters |
| **k-d tree, R-tree, quadtree** | Spatial queries (nearest neighbour, rectangles) | Maps, GIS, games, collision detection |
| **Suffix array / suffix tree** | Substring search in large texts | Bioinformatics, full-text search |

## Common mistakes

- **Scanning all words for prefix queries** instead of using a trie or sorted list.
- **Union–find without path compression or union by size** (can degrade to O(n)).
- **Recomputing range sums** from scratch on every query.
- **Trusting a Bloom filter's "yes"** (false positives are possible).
- **Implementing exotic structures** when a sorted list and `bisect` would do.

## Try it

A network has 1 million computers and links are added over time. You must answer "are A and B connected?" after each addition. What structure would you use and how fast is it?

Possible answer: union–find: each new link is a `union`, each question a pair of `find` calls. With path compression and union by size, each operation costs nearly constant amortised time (inverse Ackermann, below 5 for any practical n), so millions of operations run in well under a second. (If links can also be removed, the problem is much harder: dynamic connectivity.)

## Summary

- Tries store strings by prefix, giving O(L) lookups and fast prefix enumeration (autocomplete, routing).
- Union–find tracks connected groups and detects cycles in nearly constant amortised time.
- Segment and Fenwick trees, Bloom filters, spatial trees and suffix structures solve specialised queries efficiently; reach for them when general structures struggle.

## Key terms

- **Trie:** A tree of characters for prefix-based lookup.
- **Union–find:** A structure tracking disjoint sets.
- **Path compression:** Flattening trees during finds.
- **Segment tree:** A tree for range queries with updates.
- **Bloom filter:** A probabilistic set membership structure.
- **Spatial index:** A structure for geometric queries.
