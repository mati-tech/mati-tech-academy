---
title: Performance in modern C++
module: 6
position: 2
minutes: 30
objectives:
  - Measure before optimising with profilers and benchmarks
  - Avoid needless allocations and copies
  - Write cache-friendly data layouts
skills: [cpp-resource-management]
sources:
  - title: "Google Benchmark user guide"
    url: https://github.com/google/benchmark/blob/main/docs/user_guide.md
  - title: "C++ Core Guidelines: Performance"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-performance
  - title: "GCC optimize options"
    url: https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html
---

## Why this matters

People choose C++ for speed, but speed doesn't come automatically. Most slow C++ programs are slow for a few reasons: building without optimisation, too many heap allocations, needless copies, poor memory layout and the wrong algorithm. The rule that saves the most time: **measure first**.

## Measure first

- Build release code with optimisation: `-O2` (or CMake `-DCMAKE_BUILD_TYPE=Release`). Debug builds can be 10× slower.
- **Profile** the whole program to find hot spots: `perf` on Linux, Visual Studio Profiler, Instruments on macOS, or Tracy for games.
- **Benchmark** small pieces with Google Benchmark, which repeats runs and stops the compiler optimising your test away.
- Change one thing at a time and keep the change only if the measurement improves.

## Allocations and copies

Heap allocation is one of the most common costs. This program counts them:

```cpp
#include <cstdlib>
#include <iostream>
#include <new>
#include <string>
#include <string_view>
#include <vector>

static int allocations = 0;
void* operator new(std::size_t size) {                  // count every heap allocation
    ++allocations;
    if (void* p = std::malloc(size)) return p;
    throw std::bad_alloc{};
}
void operator delete(void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }

std::size_t count_by_copy(std::string text) { return text.size(); }         // copies the string
std::size_t count_by_view(std::string_view text) { return text.size(); }    // no copy

int main() {
    allocations = 0;
    std::vector<int> grow;
    for (int i = 0; i < 1000; ++i) grow.push_back(i);
    std::cout << "push_back without reserve: " << allocations << " allocations\n";

    allocations = 0;
    std::vector<int> planned;
    planned.reserve(1000);
    for (int i = 0; i < 1000; ++i) planned.push_back(i);
    std::cout << "push_back with reserve:    " << allocations << " allocation\n";

    const std::string report(200, 'x');
    allocations = 0;
    for (int i = 0; i < 100; ++i) count_by_copy(report);
    std::cout << "pass by value:  " << allocations << " allocations\n";
    allocations = 0;
    for (int i = 0; i < 100; ++i) count_by_view(report);
    std::cout << "pass by view:   " << allocations << " allocations\n";
}
```

```text
push_back without reserve: 11 allocations
push_back with reserve:    1 allocation
pass by value:  100 allocations
pass by view:   0 allocations
```

Without `reserve`, the vector reallocates each time it outgrows its capacity (capacity doubles in GCC's library, so 11 times for 1000 elements). Passing a long string by value copies it on every call; `std::string_view` or `const std::string&` copies nothing.

## Cache-friendly layout

Memory is far slower than the CPU, which reads it in **cache lines** (usually 64 bytes). Code that walks memory in order is fast; code that jumps around is slow.

- `std::vector<T>` beats `std::list<T>` for iteration, often by 10× or more, because elements are contiguous.
- `std::vector<Particle>` beats `std::vector<std::unique_ptr<Particle>>` when you loop over all particles.
- For hot loops over one field, a **structure of arrays** (`std::vector<float> x, y;`) can beat an array of structures.
- Traverse 2D data row by row in the order it's stored.

## Other common wins

- **Choose a better algorithm** first: O(n log n) beats a micro-optimised O(n²).
- **Move instead of copy** (`std::move`, return by value).
- **Avoid `std::endl`** in loops: it flushes the stream each time. Use `'\n'`.
- **`constexpr`** moves work to compile time.
- **Avoid virtual calls in the hottest loops** when the type is known.

## Common mistakes

- **Optimising without measuring**, often the wrong code.
- **Benchmarking debug builds.**
- **Micro-optimising** while the algorithm is O(n²).
- **Pointer-heavy data structures** that defeat the cache.
- **Making code unreadable** for gains of 1%.

## Try it

A function `std::vector<std::string> names()` is called in a loop and its result passed to `void print(std::vector<std::string> v)`. Name two allocation fixes.

Possible answer: change `print` to take `const std::vector<std::string>&` (or `std::span<const std::string>`) so the vector isn't copied, and call `names()` once outside the loop if its result doesn't change. If `names()` builds the vector with `push_back`, `reserve` it first.

## Summary

- Measure with release builds, profilers and benchmarks before changing code.
- Reduce heap allocations and copies: `reserve`, references, `string_view`, moves.
- Keep data contiguous and access it in order; fix the algorithm before micro-optimising.

## Key terms

- **Profiler:** A tool that shows where a program spends its time.
- **Benchmark:** A repeatable timing of a small piece of code.
- **Heap allocation:** Requesting memory at run time with `new` or a container.
- **Cache line:** The block of memory the CPU loads at once, usually 64 bytes.
- **Structure of arrays:** Storing each field in its own array for faster loops.
