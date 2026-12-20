---
title: Concurrency basics
module: 6
position: 1
minutes: 30
objectives:
  - Start and join threads safely with std::jthread
  - Protect shared data with mutexes and atomics
  - Run tasks with std::async and futures
skills: [cpp-generic-concurrent]
sources:
  - title: "cppreference: Concurrency support library"
    url: https://en.cppreference.com/w/cpp/thread
  - title: "C++ Core Guidelines: Concurrency and parallelism"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-concurrency
---

## Why this matters

Modern CPUs have many cores, and servers, games and data tools use them all. C++ gives direct control over threads, which brings speed and a new class of bugs: **data races** (undefined behaviour), **deadlocks** and results that change from run to run.

## Threads, mutexes and atomics

```cpp
#include <atomic>
#include <future>
#include <iostream>
#include <mutex>
#include <numeric>
#include <thread>
#include <vector>

int main() {
    // 1. A data race fixed with std::atomic
    std::atomic<int> hits{0};
    {
        std::vector<std::jthread> workers;                  // jthread joins automatically when destroyed
        for (int t = 0; t < 4; ++t)
            workers.emplace_back([&hits] { for (int i = 0; i < 100'000; ++i) ++hits; });
    }                                                       // all four threads joined here
    std::cout << "hits = " << hits << '\n';

    // 2. A mutex protecting a container
    std::vector<int> results;
    std::mutex results_mutex;
    {
        std::vector<std::jthread> workers;
        for (int t = 1; t <= 3; ++t)
            workers.emplace_back([&, t] {
                int value = t * t;                          // work outside the lock
                std::scoped_lock lock(results_mutex);       // RAII lock, released at end of scope
                results.push_back(value);
            });
    }
    std::cout << "sum of squares = " << std::accumulate(results.begin(), results.end(), 0) << '\n';

    // 3. Tasks with results: std::async returns a future
    std::vector<int> data(1'000'000);
    std::iota(data.begin(), data.end(), 1);
    auto mid = data.begin() + data.size() / 2;
    auto first_half = std::async(std::launch::async, [&] { return std::accumulate(data.begin(), mid, 0LL); });
    long long second_half = std::accumulate(mid, data.end(), 0LL);
    std::cout << "total = " << first_half.get() + second_half << '\n';   // get() waits for the task
}
```

```text
hits = 400000
sum of squares = 14
total = 500000500000
```

If `hits` were a plain `int`, the total would usually be less than 400000 and differ each run: `++hits` is read-modify-write, and threads overwrite each other's updates. That's a **data race**, and it's undefined behaviour.

## The tools

| Tool | Use |
|---|---|
| `std::jthread` | A thread that joins on destruction and supports stop requests (C++20). Prefer it to `std::thread`, which terminates the program if you forget to join |
| `std::mutex` + `std::scoped_lock` | Protect data touched by several threads; `scoped_lock` can lock several mutexes without deadlock |
| `std::atomic<T>` | Simple shared counters and flags |
| `std::condition_variable` | Wait until another thread signals a condition (queues) |
| `std::async` / `std::future` | Run a task and get its result or exception later |
| Parallel algorithms | `std::sort(std::execution::par, ...)` for data parallelism |

## Deadlocks and good habits

A **deadlock** happens when thread A holds lock 1 and waits for lock 2 while thread B holds lock 2 and waits for lock 1. Avoid it by locking in a fixed order, using `std::scoped_lock(m1, m2)`, and never calling unknown code while holding a lock.

Good habits: share as little as possible (give each thread its own data, then combine), keep locked sections short, prefer tasks and thread pools to raw threads, and test with **ThreadSanitizer**.

## Common mistakes

- **Unprotected shared data**, a data race.
- **Forgetting to join a `std::thread`**, which calls `std::terminate`.
- **Holding locks during slow work** such as I/O.
- **Capturing locals by reference in threads that outlive them.**
- **Expecting more threads to always be faster**: threads have overhead and contend for memory.

## Try it

Change the first example to give each thread its own local counter and add them at the end, with no atomic. Why is this usually faster?

Possible answer: each thread counts into its own `int` and writes the result into its own slot of a `std::vector<int> partial(4)`, then the main thread sums `partial` after joining. It's faster because threads don't contend for one shared memory location on every increment.

## Summary

- Use `std::jthread` for threads, mutexes with `std::scoped_lock` for shared data, and atomics for simple counters.
- Data races are undefined behaviour; deadlocks come from inconsistent lock ordering.
- Share little, lock briefly, prefer tasks, and run ThreadSanitizer.

## Key terms

- **Thread:** An independent path of execution in a program.
- **Data race:** Unsynchronised concurrent access to memory where at least one access writes.
- **Mutex:** A lock allowing one thread at a time into a critical section.
- **Atomic:** An operation or type that can't be observed half-done.
- **Deadlock:** Threads waiting on each other forever.
- **Future:** A handle to a result that will be available later.
