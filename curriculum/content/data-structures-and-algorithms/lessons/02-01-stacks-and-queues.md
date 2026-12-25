---
title: Stacks and queues
module: 2
position: 1
minutes: 30
objectives:
  - Implement stacks and queues
  - Apply them to parsing and scheduling
  - Use deques
skills: [data-structure-implementation]
sources:
  - title: "Python documentation: collections.deque"
    url: https://docs.python.org/3/library/collections.html#collections.deque
  - title: "Python documentation: queue module"
    url: https://docs.python.org/3/library/queue.html
  - title: "Sedgewick and Wayne: Algorithms, 4th ed. (stacks and queues)"
    url: https://algs4.cs.princeton.edu/13stacks/
---

## Why this matters

Stacks and queues are everywhere once you look: the "undo" history in an editor and the browser's back button (stacks), the call stack that makes function calls work, the print queue, message queues between services, the order in which a web server handles requests (queues), and breadth-first search (lesson 5.1). They're simple, but they turn messy problems (matching brackets, evaluating expressions, scheduling fairly) into clean algorithms.

## Stacks: last in, first out

Operations: `push` (add on top), `pop` (remove the top), `peek`. All O(1). In Python, a list's `append` and `pop()` work at the end, so a list is a fine stack.

Uses: undo, function calls and recursion, depth-first search, parsing nested structures, evaluating expressions.

## Queues: first in, first out

Operations: `enqueue` (add at the back), `dequeue` (remove from the front). A Python list is a **bad** queue: `pop(0)` is O(n). Use `collections.deque` (O(1) at both ends), or `queue.Queue` for thread-safe producer–consumer code.

```python
from collections import deque
import time

def balanced(text):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for i, ch in enumerate(text):
        if ch in "([{": stack.append((ch, i))
        elif ch in pairs:
            if not stack or stack[-1][0] != pairs[ch]:
                return f"unexpected '{ch}' at position {i}"
            stack.pop()
    return "balanced" if not stack else f"unclosed '{stack[-1][0]}' from position {stack[-1][1]}"

for s in ["f(a[i], {k: v})", "if (x > [1, 2) ]", "print((1 + 2)", "{[()()]}"]:
    print(f"{s:20} -> {balanced(s)}")

# queue performance: list.pop(0) versus deque.popleft()
for n in (20_000, 40_000, 80_000):
    lst, dq = list(range(n)), deque(range(n))
    t0 = time.perf_counter()
    while lst: lst.pop(0)
    t_list = time.perf_counter() - t0
    t0 = time.perf_counter()
    while dq: dq.popleft()
    t_deque = time.perf_counter() - t0
    print(f"dequeue {n:6} items: list.pop(0) {t_list * 1e3:7.1f} ms   deque.popleft() {t_deque * 1e3:5.1f} ms")
```

```text
f(a[i], {k: v})      -> balanced
if (x > [1, 2) ]     -> unexpected ')' at position 13
print((1 + 2)        -> unclosed '(' from position 5
{[()()]}             -> balanced
dequeue  20000 items: list.pop(0)    27.5 ms   deque.popleft()   0.8 ms
dequeue  40000 items: list.pop(0)   116.0 ms   deque.popleft()   1.4 ms
dequeue  80000 items: list.pop(0)   464.5 ms   deque.popleft()   2.9 ms
```

The stack solves bracket matching in one pass and gives precise error positions, the same idea compilers and editors use. For queues, the list's time grows quadratically (each `pop(0)` shifts everything), while the deque stays linear.

## Variations

- **Deque** (double-ended queue): O(1) push and pop at both ends; also a sliding window with `maxlen`.
- **Priority queue**: remove the smallest (or most urgent) item first, implemented with a heap (lesson 4.2).
- **Circular buffer** (ring buffer): a fixed array with head and tail indices, used in audio, networking and logging.
- **Monotonic stack/queue**: keeps elements in sorted order to answer "next greater element" or sliding-window maximum in O(n).

## Common mistakes

- **Using a list as a queue** with `pop(0)`.
- **Popping from an empty stack** without checking.
- **Unbounded queues** in servers (lesson 4.2 of the Performance course).
- **Confusing LIFO and FIFO** when designing processing order.
- **Recursion that's too deep** (Python's default recursion limit is about 1,000): use an explicit stack.

## Try it

Evaluate the postfix (reverse Polish) expression `3 4 + 2 *` with a stack. Show the stack after each token.

Possible answer: `3` → [3]; `4` → [3, 4]; `+` → pop 4 and 3, push 7 → [7]; `2` → [7, 2]; `*` → pop 2 and 7, push 14 → [14]. The result is 14. Calculators and many virtual machines (the JVM, CPython's bytecode interpreter) work this way.

## Summary

- Stacks (LIFO) support push, pop and peek in O(1); they handle nesting, undo, recursion and DFS.
- Queues (FIFO) need O(1) operations at both ends: use `collections.deque`, never `list.pop(0)` in loops.
- Variants include deques, priority queues, ring buffers and monotonic stacks.

## Key terms

- **Stack:** Last-in, first-out collection.
- **Queue:** First-in, first-out collection.
- **Deque:** Double-ended queue.
- **Call stack:** The stack of active function calls.
- **Ring buffer:** A fixed-size circular queue.
