---
title: Copy and move semantics
module: 3
position: 3
minutes: 30
objectives:
  - Explain copying, moving and std::move
  - Write copy and move operations when needed
  - Apply the rule of zero and the rule of five
skills: [cpp-resource-management]
sources:
  - title: "cppreference: Move constructors"
    url: https://en.cppreference.com/w/cpp/language/move_constructor
  - title: "cppreference: The rule of three/five/zero"
    url: https://en.cppreference.com/w/cpp/language/rule_of_three
  - title: "C++ Core Guidelines: C.21 If you define or delete any copy, move, or destructor function, define or delete them all"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#c21-if-you-define-or-delete-any-copy-move-or-destructor-function-define-or-delete-them-all
---

## Why this matters

Values in C++ are copied by default: passing a `std::vector` by value copies every element. Since C++11, objects can instead be **moved**: their resources are transferred, which is as cheap as copying a pointer. Move semantics are why modern C++ can return big objects from functions efficiently and why `unique_ptr` works. Getting them wrong causes slow code or, in classes that manage resources, double frees.

## Copy vs move

- **Copy**: create an independent duplicate (`std::string b = a;`). Both remain valid.
- **Move**: steal the source's resources (`std::string b = std::move(a);`). `a` is left in a **valid but unspecified** state (usually empty); you may assign to it or destroy it, but don't rely on its value.
- `std::move` doesn't move anything itself; it's a cast that says "you may move from this".

Moves happen automatically from temporaries and when returning local variables (often the compiler goes further and constructs the result directly in place: **copy elision**).

## Seeing it happen

```cpp
#include <iostream>
#include <string>
#include <utility>
#include <vector>

struct Tracker {
    std::string name;
    explicit Tracker(std::string n) : name{std::move(n)} {}
    Tracker(const Tracker& o) : name{o.name} { std::cout << "copy " << name << '\n'; }
    Tracker(Tracker&& o) noexcept : name{std::move(o.name)} { std::cout << "move " << name << '\n'; }
    Tracker& operator=(const Tracker&) = default;
    Tracker& operator=(Tracker&&) noexcept = default;
    ~Tracker() = default;
};

Tracker make(const std::string& n) { Tracker t{n}; return t; }   // returned without copying

int main() {
    Tracker a{"a"};
    Tracker b = a;                       // copy
    Tracker c = std::move(a);            // move: a.name is now unspecified (here: empty)
    std::cout << "a after move: '" << a.name << "'\n";
    Tracker d = make("d");               // no copy or move printed: copy elision
    b.name = "b";                        // rename the copies so the output below is easier to follow
    c.name = "c";
    std::vector<Tracker> v;
    v.reserve(2);
    v.push_back(b);                      // copies b into the vector
    v.push_back(std::move(c));           // moves c into the vector
    v.emplace_back("e");                 // constructs in place: neither copy nor move
    std::cout << v.size() << " in vector, d = " << d.name << '\n';
}
```

```text
copy a
move a
a after move: ''
copy b
move c
move b
move c
3 in vector, d = d
```

Notice the third `push_back` (via `emplace_back`) exceeded the reserved capacity of 2, so the vector reallocated and **moved** the existing elements, because the move constructor is `noexcept`. Without `noexcept`, `std::vector` would copy them to keep its strong exception guarantee.

## When to write them: rule of zero, rule of five

- **Rule of zero** (the usual case): if members are standard types (`std::string`, `std::vector`, `std::unique_ptr`), write **none** of the destructor, copy constructor, copy assignment, move constructor or move assignment. The compiler generates correct ones.
- **Rule of five**: a class that directly manages a resource (a raw buffer, a file handle, a GPU texture) and defines one of the five should define or `= delete` all five, so copying and moving behave correctly. Mark moves `noexcept`.
- Often the best fix is to wrap the raw resource in a small RAII type (or `unique_ptr` with a custom deleter) and then apply the rule of zero to everything else.

## Practical patterns

- Pass "sink" parameters (that will be stored) **by value and move**: `Person(std::string name) : name_{std::move(name)} {}` handles both copies and moves efficiently.
- Return local objects **by value**; don't `return std::move(local);` (it can prevent copy elision).
- Don't use a variable after moving from it (except to reassign).
- Use `emplace_back` to construct elements in place.

## Common mistakes

- **Using an object after `std::move`.**
- **Defining a destructor** that frees a raw pointer but forgetting copy operations: copies share the pointer and both free it (double free).
- **Move constructors without `noexcept`**, slowing vectors.
- **`return std::move(x);`** for local variables.

## Try it

A class `Image` holds `unsigned char* pixels_` allocated with `new[]`, and has a destructor that calls `delete[]`. What goes wrong when you copy an `Image`, and what are two ways to fix it?

Possible answer: the default copy copies the pointer, so two images share the buffer and both `delete[]` it: a double free (and changes to one affect the other). Fix 1 (best): replace the raw pointer with `std::vector<unsigned char>` (rule of zero: copies and moves just work). Fix 2: implement all five special members (deep copy in copy operations, pointer transfer in `noexcept` moves) or delete copying if images shouldn't be copied.

## Summary

- Copies duplicate; moves transfer resources and leave the source valid but unspecified; `std::move` is a cast.
- Returning by value is cheap thanks to moves and copy elision; `noexcept` moves let containers move elements.
- Prefer the rule of zero; when managing a raw resource, follow the rule of five or wrap the resource.

## Key terms

- **Move semantics:** Transferring resources instead of copying them.
- **std::move:** A cast enabling a move.
- **Copy elision:** The compiler constructing a result directly in place.
- **Rule of five:** Destructor, copy constructor/assignment and move constructor/assignment go together.
- **noexcept:** A promise that a function won't throw.
