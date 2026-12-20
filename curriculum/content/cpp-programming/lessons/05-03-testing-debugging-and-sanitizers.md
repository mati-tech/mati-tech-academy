---
title: Testing, debugging and sanitizers
module: 5
position: 3
minutes: 30
objectives:
  - Write unit tests for C++ code
  - Find memory and undefined-behaviour bugs with sanitizers
  - Use a debugger and warnings as a first line of defence
skills: [cpp-resource-management]
sources:
  - title: "GoogleTest Primer"
    url: https://google.github.io/googletest/primer.html
  - title: "Clang AddressSanitizer"
    url: https://clang.llvm.org/docs/AddressSanitizer.html
  - title: "Clang UndefinedBehaviorSanitizer"
    url: https://clang.llvm.org/docs/UndefinedBehaviorSanitizer.html
  - title: "GDB documentation"
    url: https://sourceware.org/gdb/documentation/
---

## Why this matters

C++ bugs can be silent: reading past an array or using freed memory may "work" for months, then crash in production or become a security hole. Professionals catch them with layers of defence: **compiler warnings**, **unit tests**, **sanitizers** and a **debugger**.

## Layer 1: warnings

Compile with `-Wall -Wextra -Wpedantic` (GCC/Clang) or `/W4` (MSVC), and treat warnings as errors in CI (`-Werror`). Add **clang-tidy** for deeper static checks such as use-after-move and missing `override`.

## Layer 2: unit tests

Real projects use a framework: **GoogleTest** or **Catch2**, wired into CMake with `enable_testing()` and run with `ctest`. A GoogleTest test looks like:

```text
#include <gtest/gtest.h>
#include "pricing.hpp"

TEST(Pricing, AppliesDiscount) {
    EXPECT_DOUBLE_EQ(apply_discount(1000, 20), 800);
}
TEST(Pricing, RejectsNegativePercent) {
    EXPECT_THROW(apply_discount(1000, -5), std::invalid_argument);
}
```

The idea is the same without a framework. This tiny version runs here:

```cpp
#include <iostream>
#include <stdexcept>

double apply_discount(double price, double percent) {
    if (percent < 0 || percent > 100) throw std::invalid_argument("percent must be 0-100");
    return price * (1 - percent / 100);
}

int failures = 0;
void check(bool ok, const char* what) {
    std::cout << (ok ? "PASS " : "FAIL ") << what << '\n';
    if (!ok) ++failures;
}

int main() {
    check(apply_discount(1000, 20) == 800, "20% off 1000 is 800");
    check(apply_discount(1000, 0) == 1000, "0% changes nothing");
    bool threw = false;
    try { apply_discount(1000, -5); } catch (const std::invalid_argument&) { threw = true; }
    check(threw, "negative percent throws");
    std::cout << failures << " failed\n";
    return failures == 0 ? 0 : 1;          // non-zero exit fails the CI job
}
```

```text
PASS 20% off 1000 is 800
PASS 0% changes nothing
PASS negative percent throws
0 failed
```

Test edge cases (empty, zero, maximum, invalid) and every bug you fix.

## Layer 3: sanitizers

Sanitizers add run-time checks during compilation. This function has an off-by-one bug:

```text
int sum_first(const std::vector<int>& v, std::size_t n) {
    int total = 0;
    for (std::size_t i = 0; i <= n; ++i) total += v.data()[i];   // <= should be <
    return total;
}
// called as sum_first(v, v.size()) with v = {1, 2, 3}
```

Built normally, it may print a plausible-looking number. Built with AddressSanitizer and UndefinedBehaviorSanitizer:

```text
g++ -std=c++23 -g -fsanitize=address,undefined -fno-omit-frame-pointer bug.cpp -o bug && ./bug
```

it stops immediately (output trimmed):

```text
==2043==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x50200000001c
READ of size 4 at 0x50200000001c thread T0
    #0 in sum_first(std::vector<int> const&, unsigned long) bug.cpp:6
    #1 in main bug.cpp:12
0x50200000001c is located 0 bytes after 12-byte region
allocated by thread T0 here:
    ...
    #7 in main bug.cpp:11
```

It tells you **what** (reading 4 bytes past a 12-byte buffer), **where** (line 6) and **where the memory came from** (line 11).

| Sanitizer | Flag | Finds |
|---|---|---|
| AddressSanitizer | `-fsanitize=address` | Out-of-bounds, use-after-free, double free, leaks |
| UndefinedBehaviorSanitizer | `-fsanitize=undefined` | Signed overflow, null dereference, bad shifts |
| ThreadSanitizer | `-fsanitize=thread` | Data races (use on its own, not with ASan) |
| MemorySanitizer (Clang) | `-fsanitize=memory` | Reading uninitialised memory |

Run your test suite with sanitizers in CI. They slow code down (about 2× for ASan), so they're for testing, not release builds.

## Layer 4: the debugger

Build with `-g -O0`, then in GDB (or LLDB, or your IDE): `break sum_first`, `run`, `next`, `step`, `print total`, `backtrace`. When a program crashes, `backtrace` shows the chain of calls that led there. Using the IDE debugger (VS Code, CLion, Visual Studio) is the same with buttons.

## Common mistakes

- **Ignoring warnings** because "it compiles".
- **Debugging by `std::cout`** for problems a debugger or sanitizer would explain in seconds.
- **Testing only the happy path.**
- **Never running sanitizers**, so memory bugs reach production.
- **Assuming "it works on my machine"** means there's no undefined behaviour.

## Try it

Write a test for the `sum_first` bug that would fail, fix the loop, and say which sanitizer flag catches the original.

Possible answer: test `sum_first({1, 2, 3}, 3) == 6`; the fix is `i < n` (and `n <= v.size()` should be checked); `-fsanitize=address` reports the heap-buffer-overflow.

## Summary

- Layer your defences: strict warnings, unit tests, sanitizers in CI, and a debugger.
- AddressSanitizer and UBSan turn silent memory bugs into clear reports with file and line.
- Test edge cases and every fixed bug.

## Key terms

- **Unit test:** An automated check of one small piece of code.
- **Sanitizer:** Compiler-inserted run-time checks for a class of bugs.
- **Heap-buffer-overflow:** Accessing memory past the end of a heap allocation.
- **Data race:** Two threads accessing the same memory without synchronisation, one writing.
- **Backtrace:** The list of active function calls at a point in execution.
