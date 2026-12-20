---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Review a piece of C++ code for safety and modern style
  - Show the course outcomes in a final quiz
skills: [cpp-fundamentals, cpp-resource-management, cpp-generic-concurrent]
sources:
  - title: "C++ Core Guidelines"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines
  - title: "cppreference"
    url: https://en.cppreference.com/
---

## You've reached the end

You can now write modern C++: build projects with CMake; use types, references and `const`; write functions, classes and RAII wrappers; reason about pointers, lifetimes and ownership with smart pointers; use copy and move semantics; write templates constrained by concepts; use containers, algorithms, ranges and lambdas; handle errors with exceptions, `std::optional` and `std::expected`; design interfaces with virtual functions or `std::variant`; test and find bugs with sanitizers; write safe concurrent code; and measure and improve performance. The final quiz checks the ideas; the capstone asks you to build a real program.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain where C++ is used; build with g++/CMake; use types, references and `const` |
| 2. Building blocks | Write functions and overloads; use strings, vectors and `std::format`; write classes with RAII |
| 3. Memory and ownership | Explain stack, heap and lifetimes; use `unique_ptr`/`shared_ptr`; apply the rule of zero and moves |
| 4. Generic code | Write templates and concepts; pick containers; use algorithms, ranges and lambdas |
| 5. Robust programs | Choose an error-handling style; build class hierarchies or variants; test with sanitizers |
| 6. Concurrency and speed | Use `jthread`, mutexes and atomics; measure and remove allocations and copies |

## Review a piece of code

Before the quiz, find the problems in this function:

```text
std::vector<Order>* load(char* path) {
    FILE* f = fopen(path, "r");
    auto* orders = new std::vector<Order>();
    if (!f) return NULL;
    // ... read orders ...
    for (int i = 0; i <= orders->size(); i++) total += (*orders)[i].price;
    return orders;
}
```

Problems: an owning raw pointer (return `std::vector<Order>` by value); a leak of `orders` when the file fails to open; `FILE*` never closed (use `std::ifstream`, RAII); `char*` instead of `const std::filesystem::path&`; `NULL` instead of an error type (use `std::expected`); an off-by-one `<=` and a signed/unsigned comparison (use a range-for or `std::accumulate`); and a hidden global `total`.

## Where to go next

- **Courses here:** C Programming and Embedded Systems Fundamentals for hardware work, Data Structures and Algorithms, Computer Architecture, Game Development, Automotive Software Engineering.
- **Books and references:** *A Tour of C++* (Stroustrup), *Effective Modern C++* (Meyers), the C++ Core Guidelines and cppreference.
- **Practice:** contribute to an open-source C++ project, solve problems on competitive programming sites in C++, and read the source of libraries you use.

## Key terms

- **RAII:** Tying resource lifetime to object lifetime.
- **Rule of zero:** Let members manage resources so the class needs no special functions.
- **Move semantics:** Transferring resources instead of copying them.
- **Concept:** Named requirements on a template type.
- **Undefined behaviour:** Code the standard gives no meaning to, such as data races and out-of-bounds access.
