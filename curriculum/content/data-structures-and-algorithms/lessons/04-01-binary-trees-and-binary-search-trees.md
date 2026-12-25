---
title: Binary trees and binary search trees
module: 4
position: 1
minutes: 35
objectives:
  - Traverse binary trees
  - Implement search, insertion and deletion in BSTs
  - Explain why balance matters
skills: [data-structure-implementation]
sources:
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (binary search trees)"
    url: https://algs4.cs.princeton.edu/32bst/
  - title: "MIT 6.006: Binary trees"
    url: https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/
  - title: "VisuAlgo: binary search tree visualisation"
    url: https://visualgo.net/en/bst
---

## Why this matters

Trees model hierarchies everywhere: file systems, HTML documents (the DOM), organisation charts, syntax trees in compilers, decision trees in machine learning. **Binary search trees (BSTs)** keep keys in sorted order while allowing insertion and deletion, supporting queries a hash table can't answer efficiently: the smallest key, the next larger key, all keys in a range. They're the basis of the balanced trees inside databases, language libraries (Java's `TreeMap`, C++'s `std::map`) and operating systems.

## Binary trees and traversals

Each node has at most two children. Traversals visit every node in O(n):

- **In-order** (left, node, right): visits a BST's keys in sorted order.
- **Pre-order** (node, left, right): copying trees, serialising.
- **Post-order** (left, right, node): deleting, computing sizes.
- **Level-order** (breadth-first, with a queue).

## Binary search trees

**BST property**: every key in a node's left subtree is smaller and every key in the right subtree is larger. Search, insertion and deletion follow one path from the root, so they cost O(h), where h is the tree's **height**: O(log n) if the tree is balanced, but O(n) if it degenerates into a chain.

```python
import random

class Node:
    __slots__ = ("key", "left", "right")
    def __init__(self, key): self.key, self.left, self.right = key, None, None

def insert(root, key):
    if root is None: return Node(key)
    node = root
    while True:                                   # iterative to avoid deep recursion
        if key < node.key:
            if node.left is None: node.left = Node(key); return root
            node = node.left
        elif key > node.key:
            if node.right is None: node.right = Node(key); return root
            node = node.right
        else: return root                         # ignore duplicates

def height(root):
    h, level = 0, [root] if root else []
    while level:
        h += 1; level = [c for n in level for c in (n.left, n.right) if c]
    return h

def in_order(root):
    out, stack, node = [], [], root
    while stack or node:
        while node: stack.append(node); node = node.left
        node = stack.pop(); out.append(node.key); node = node.right
    return out

def range_query(node, lo, hi, out):               # all keys in [lo, hi], visiting only relevant subtrees
    if node is None: return out
    if lo < node.key: range_query(node.left, lo, hi, out)
    if lo <= node.key <= hi: out.append(node.key)
    if node.key < hi: range_query(node.right, lo, hi, out)
    return out

n = 2000
random.seed(5)
keys = random.sample(range(100_000), n)
for label, order in [("random insertion order", keys), ("sorted insertion order", sorted(keys))]:
    root = None
    for k in order: root = insert(root, k)
    print(f"{label:24} height {height(root):5} (log2 n is about {n.bit_length()}, n = {n})")
    assert in_order(root) == sorted(keys)
print("in-order traversal gives sorted keys: True")
print("keys in [500, 2500]:", range_query(root, 500, 2500, []))
```

```text
random insertion order   height    24 (log2 n is about 11, n = 2000)
sorted insertion order   height  2000 (log2 n is about 11, n = 2000)
in-order traversal gives sorted keys: True
keys in [500, 2500]: [502, 671, 696, 736, 786, 822, 902, 1067, 1189, 1264, 1306, 1321, 1322, 1517, 1598, 1619, 1631, 1655, 1718, 1730, 1862, 1884, 1895, 1897, 1908, 1953, 1994, 2075, 2119, 2150, 2178, 2235, 2281, 2296, 2368, 2422, 2449, 2452]
```

Inserting keys in random order gives a reasonably shallow tree (a small multiple of log₂ n), but inserting them already sorted produces a chain of height n: every operation becomes a linear scan. Real systems can't rely on random input, so they use **self-balancing** trees (lesson 4.2).

## Deletion

Three cases: a leaf (remove it), one child (replace the node with its child), two children (replace the key with its in-order successor, the smallest key in the right subtree, then delete that successor). Each is O(h).

## Common mistakes

- **Assuming O(log n)** without balancing.
- **Recursive traversal** on deep, unbalanced trees (stack overflow).
- **Mishandling duplicates** (decide: ignore, count, or always go one direction).
- **Breaking the BST property** when modifying keys in place.
- **Using a BST when a hash table suffices** (no ordered queries needed).

## Try it

Insert 50, 30, 70, 20, 40, 60, 80 into an empty BST. What is the in-order traversal and the height? What happens if you insert 10, 20, 30, 40, 50, 60, 70 instead?

Possible answer: the first order gives a perfectly balanced tree of height 3 (root 50; children 30 and 70; leaves 20, 40, 60, 80); in-order traversal is 20, 30, 40, 50, 60, 70, 80. The sorted order gives a chain of height 7 (each node only has a right child): searches take up to 7 steps instead of 3.

## Summary

- Binary trees are traversed in-order, pre-order, post-order or level-order in O(n); in-order traversal of a BST yields sorted keys.
- BST operations cost O(height): O(log n) when balanced, O(n) when degenerate (for example sorted insertions).
- BSTs support ordered queries (min, max, successor, range) that hash tables don't; real systems use self-balancing variants.

## Key terms

- **Binary tree:** A tree whose nodes have at most two children.
- **BST property:** Left subtree keys smaller, right subtree keys larger.
- **Height:** Number of levels on the longest root-to-leaf path.
- **In-order traversal:** Left, node, right.
- **Successor:** The next larger key.
- **Degenerate tree:** A tree shaped like a linked list.
