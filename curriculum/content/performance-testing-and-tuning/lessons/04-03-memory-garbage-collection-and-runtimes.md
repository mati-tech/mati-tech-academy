---
title: Memory, garbage collection and runtimes
module: 4
position: 3
minutes: 35
objectives:
  - Find memory leaks and allocation hotspots
  - Tune garbage collection
  - Tune runtime and OS settings
skills: [performance-diagnosis, performance-tuning-capacity]
sources:
  - title: "Python documentation: tracemalloc and gc"
    url: https://docs.python.org/3/library/tracemalloc.html
  - title: "Oracle: HotSpot virtual machine garbage collection tuning guide"
    url: https://docs.oracle.com/en/java/javase/21/gctuning/
  - title: "Go: A guide to the Go garbage collector"
    url: https://go.dev/doc/gc-guide
---

## Why this matters

Memory problems show up as performance problems: a service whose memory grows slowly until it's killed every few days (a leak); latency spikes when the garbage collector pauses; CPU wasted allocating and freeing millions of short-lived objects; swapping when a host runs out of RAM. Soak tests exist largely to catch these. Understanding how your runtime manages memory, and which few settings matter, prevents mysterious slowdowns.

## Finding leaks and allocation hotspots

A leak in a garbage-collected language is memory that's still referenced but no longer needed: caches without limits, lists that only grow, listeners never removed, objects held by closures or globals. Compare memory snapshots over time:

```python
import tracemalloc, gc

_request_log = []                                          # a module-level list that is never trimmed

def handle_request(i):
    payload = {"id": i, "body": "x" * 2000, "headers": {"user-agent": "test"}}
    _request_log.append(payload)                           # the leak: every request is kept forever
    return len(payload["body"])

tracemalloc.start()
for i in range(1000): handle_request(i)
snap1 = tracemalloc.take_snapshot()
for i in range(1000, 6000): handle_request(i)
snap2 = tracemalloc.take_snapshot()
print("top memory growth between snapshots:")
for stat in snap2.compare_to(snap1, "lineno")[:3]:
    print(f"  {stat.size_diff / 1024:8.0f} KiB  {stat.count_diff:6} blocks  {stat.traceback[0]}")
current, peak = tracemalloc.get_traced_memory()
print(f"traced memory now {current / 1e6:.1f} MB (peak {peak / 1e6:.1f} MB)")
_request_log.clear(); gc.collect()
print(f"after removing the references: {tracemalloc.get_traced_memory()[0] / 1e6:.2f} MB")
```

```text
top memory growth between snapshots:
      1797 KiB   20000 blocks  <string>:6
       156 KiB    5000 blocks  <string>:13
        43 KiB       0 blocks  <string>:7
traced memory now 2.4 MB (peak 2.4 MB)
after removing the references: 0.00 MB
```

The comparison points to the exact line allocating the growing memory. Equivalent tools: heap dumps and Eclipse MAT for the JVM, `pprof` heap profiles for Go, Chrome DevTools memory snapshots for Node.js, Valgrind/heaptrack for C/C++.

## Garbage collection

- **Generational collectors** (JVM, .NET, Python's cycle collector, V8) assume most objects die young, so they collect young objects often and cheaply.
- **Pauses**: stop-the-world phases add latency spikes. Modern collectors (JVM G1, ZGC, Shenandoah; Go's concurrent collector) keep pauses short, trading some throughput and memory.
- **Heap size** is the main knob: too small means frequent GC and high CPU; too large can mean longer pauses and wasted memory. In containers, set heap relative to the container limit (`-XX:MaxRAMPercentage`, `GOMEMLIMIT`).
- **Reduce allocation**: reuse buffers, avoid creating objects in hot loops, stream rather than load entire files, use efficient data structures (arrays instead of many small objects).
- **Python**: reference counting frees most objects immediately; the cycle collector handles cycles; `gc.freeze()` after start-up can help forked worker processes; big wins usually come from fewer objects (NumPy arrays, `__slots__`).

Measure GC with logs (`-Xlog:gc*`, `GODEBUG=gctrace=1`, `gc.callbacks` in Python) and correlate pauses with latency spikes.

## Runtime and OS settings that commonly matter

- **File descriptor limits** (`ulimit -n`) for services with many connections.
- **TCP settings**: listen backlog (`somaxconn`), keep-alive, connection reuse; ephemeral port exhaustion for clients making many outbound connections.
- **Thread pools and worker counts** in servers (Gunicorn workers, Tomcat threads, Node cluster size) matched to cores and workload.
- **JIT warm-up** (JVM, .NET): exclude from tests, consider warm-up traffic before joining load balancers.
- **Container limits**: CPU throttling (lesson 3.2) and memory limits (OOM kills).
- **Transparent huge pages**, NUMA and CPU frequency scaling for latency-sensitive systems (measure before changing).

Change one setting at a time and confirm with a load test; many "tuning guides" recommend settings that don't help your workload.

## Common mistakes

- **Unbounded in-memory caches and lists.**
- **Heap sizes ignoring container limits.**
- **Short soak tests** that never reveal leaks.
- **Copying tuning flags** from blog posts without measuring.
- **Ignoring allocation rates** in hot paths.

## Try it

A Java service's p99 latency spikes to 2 s every few minutes, while CPU and request rate are steady. GC logs show full collections at those times with a 4 GB heap nearly full. What would you investigate and try?

Possible answer: check for a leak or a large retained structure (heap dump after a few hours, compare object counts); if memory is legitimately used, the heap is too small for the live set, causing full GCs: increase the heap (within container limits) or reduce retained data; consider a low-pause collector (G1 tuning, ZGC); reduce allocation in hot paths; confirm with GC logs and latency percentiles under a soak test.

## Summary

- Find leaks by comparing memory snapshots over time; find allocation hotspots with heap profilers.
- Garbage collectors trade throughput, pause times and memory; heap size, collector choice and allocation rates matter most.
- Check runtime and OS limits (file descriptors, TCP, workers, container limits), changing one thing at a time and verifying.

## Key terms

- **Memory leak:** Memory that stays allocated but is no longer needed.
- **Garbage collection:** Automatic reclamation of unused memory.
- **GC pause:** Time application threads are stopped for collection.
- **Heap:** Memory for dynamically allocated objects.
- **Allocation rate:** Memory allocated per second.
- **OOM kill:** The kernel terminating a process for exceeding memory.
