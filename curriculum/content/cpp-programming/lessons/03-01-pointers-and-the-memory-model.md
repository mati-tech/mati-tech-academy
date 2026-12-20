---
title: Pointers and the memory model
module: 3
position: 1
minutes: 30
objectives:
  - Explain stack, heap and object lifetime
  - Use raw pointers and references correctly
  - Recognise dangling pointers and leaks
skills: [cpp-resource-management]
sources:
  - title: "cppreference: Pointer declaration"
    url: https://en.cppreference.com/w/cpp/language/pointer
  - title: "cppreference: Lifetime"
    url: https://en.cppreference.com/w/cpp/language/lifetime
  - title: "C++ Core Guidelines: R.3 A raw pointer (a T*) is non-owning"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#r3-a-raw-pointer-a-t-is-non-owning
---

## Why this matters

C++ gives you direct control over memory, which is where its speed comes from and where its most serious bugs live: use-after-free, dangling pointers, leaks and buffer overflows. Understanding where objects live and how long they live is essential for reading any C++ code and for avoiding these bugs.

## Stack and heap

| | Stack | Heap (free store) |
| --- | --- | --- |
| What lives there | Local variables, function parameters | Objects created with `new` (or by containers internally) |
| Lifetime | Until the end of the scope | Until deleted (by you, or by an owner such as a smart pointer or container) |
| Speed | Very fast | Slower allocation |
| Size | Limited (typically a few MB) | Large |

Most objects should be plain local variables (stack) or members. Containers like `std::vector` put their elements on the heap but manage it for you.

## Pointers

A **pointer** holds the address of an object. `&x` takes an address, `*p` accesses the object, `p->member` accesses a member, `nullptr` means "points to nothing".

```cpp
#include <iostream>
#include <string>
#include <vector>

struct Student { std::string name; int score; };

const Student* find_best(const std::vector<Student>& students) {    // non-owning pointer: may be null
    const Student* best = nullptr;
    for (const auto& s : students)
        if (!best || s.score > best->score) best = &s;
    return best;
}

int main() {
    int x = 10;
    int* p = &x;                 // p holds the address of x
    *p += 5;                     // modifies x through the pointer
    std::cout << "x = " << x << ", same address: " << std::boolalpha << (p == &x) << '\n';

    std::vector<Student> group{{"Dina", 88}, {"Amir", 93}, {"Oleg", 79}};
    if (const Student* best = find_best(group)) std::cout << "best: " << best->name << '\n';
    std::vector<Student> empty;
    std::cout << "empty group: " << (find_best(empty) == nullptr ? "no students" : "?") << '\n';
}
```

```text
x = 15, same address: true
best: Amir
empty group: no students
```

Guidelines: prefer references when something must exist; use pointers when "no object" (`nullptr`) is a valid answer or you need to reseat. A **raw pointer should never own** an object (Core Guidelines R.3): it observes, someone else is responsible for deleting.

## Lifetime bugs

```text
int* bad_pointer() {
    int local = 42;
    return &local;          // BUG: 'local' dies when the function returns -> dangling pointer
}

std::vector<int> v{1, 2, 3};
int& first = v[0];
v.push_back(4);             // BUG: may reallocate; 'first' now refers to freed memory

int* data = new int[100];
// ... an exception or early return here ...
delete[] data;              // BUG if never reached: memory leak

std::string_view sv = std::string("temporary");   // BUG: the temporary string is destroyed immediately
```

These compile without errors and often seem to work, then crash or corrupt data later: **undefined behaviour**. Compilers warn about some cases (`-Wall`), and sanitizers catch most at run time (lesson 5.3).

## new and delete

`new T` creates an object on the heap; `delete p` destroys it; arrays need `new T[n]` / `delete[] p`. In modern C++ you should almost never write them directly: use `std::vector`, `std::string`, `std::make_unique` and `std::make_shared` (next lesson).

## Pointer arithmetic and arrays

Pointers can move through arrays (`p + 1` is the next element), which is how C arrays and iterators work underneath. Going outside an array is undefined behaviour. Prefer `std::span`, iterators and range-based loops.

## Common mistakes

- **Returning pointers or references to locals.**
- **Keeping references or pointers into a vector** across insertions.
- **Owning raw pointers** with `new`/`delete`.
- **Dereferencing null pointers** without checking.

## Try it

Explain what's wrong in each snippet and fix it: (a) `const std::string& name() { std::string n = "Dina"; return n; }`; (b) `Student* s = new Student{"Amir", 90}; process(*s);` with no `delete`; (c) a loop that stores `&v[i]` in another vector, then calls `v.push_back`.

Possible answer: (a) returns a reference to a destroyed local: return `std::string` by value; (b) leaks if `delete` is missing or skipped by an exception: use a plain `Student s{"Amir", 90};` or `auto s = std::make_unique<Student>(...)`; (c) pointers dangle after reallocation: store indices instead, `reserve()` enough capacity first, or use a container with stable addresses.

## Summary

- Locals live on the stack until scope end; heap objects live until deleted, ideally by an owner.
- Pointers hold addresses and can be null; references must refer to an object; raw pointers never own.
- Avoid dangling pointers, invalidated references and leaks by using values, containers and smart pointers.

## Key terms

- **Stack:** Memory for local variables, freed at scope end.
- **Heap:** Memory for dynamically allocated objects.
- **Pointer:** A variable holding an object's address.
- **Dangling pointer:** A pointer to an object that no longer exists.
- **Memory leak:** Allocated memory that's never freed.
