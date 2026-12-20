---
title: Types, references and const
module: 1
position: 3
minutes: 30
objectives:
  - Use fundamental types, auto and initialisation
  - Pass values by value, reference and const reference
  - Apply const and constexpr
skills: [cpp-fundamentals]
sources:
  - title: "cppreference: Fundamental types"
    url: https://en.cppreference.com/w/cpp/language/types
  - title: "C++ Core Guidelines: F.16 For in parameters, pass cheaply-copied types by value and others by reference to const"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#f16-for-in-parameters-pass-cheaply-copied-types-by-value-and-others-by-reference-to-const
  - title: "learncpp: Introduction to lvalue references"
    url: https://www.learncpp.com/cpp-tutorial/lvalue-references/
---

## Why this matters

Types decide what operations are allowed, how much memory a value uses and how fast code runs. In C++ you also decide whether a function gets a **copy** or **access to the original**, which matters for both correctness and performance. And `const` turns many bugs into compile errors.

## Fundamental types and initialisation

```cpp
#include <cstdint>
#include <iostream>
#include <limits>

int main() {
    int count{42};                     // brace initialisation: no narrowing conversions allowed
    double price{19.99};
    bool in_stock{true};
    char grade{'A'};
    std::int64_t big{9'000'000'000};   // fixed-width types from <cstdint>; ' separates digits
    auto ratio = 3.0 / 4;              // auto deduces double
    // int bad{3.7};                   // error: narrowing from double to int

    std::cout << count << ' ' << price << ' ' << in_stock << ' ' << grade << ' ' << big << ' ' << ratio << '\n';
    std::cout << "int range: " << std::numeric_limits<int>::min() << " .. " << std::numeric_limits<int>::max() << '\n';
    std::cout << "sizeof int=" << sizeof(int) << " double=" << sizeof(double) << " int64=" << sizeof big << '\n';
    std::cout << 7 / 2 << ' ' << 7 % 2 << ' ' << 7.0 / 2 << '\n';   // integer division truncates
}
```

```text
42 19.99 1 A 9000000000 0.75
int range: -2147483648 .. 2147483647
sizeof int=4 double=8 int64=8
3 1 3.5
```

- Prefer `{}` initialisation; it rejects accidental narrowing. Always initialise variables: an uninitialised local `int` holds garbage, and reading it is undefined behaviour.
- `auto` deduces the type from the initialiser; use it when the type is obvious or long.
- Signed integer overflow is undefined behaviour; use wider types or checks when values can grow.

## References

A **reference** is another name for an existing object: `int& r = x;` makes `r` an alias for `x`. A reference must be initialised and can't be reseated.

## Passing to functions

```cpp
#include <iostream>
#include <string>
#include <vector>

void add_bonus_copy(int score) { score += 10; }            // changes a local copy only
void add_bonus(int& score) { score += 10; }                 // changes the caller's variable
double average(const std::vector<double>& values) {         // read-only access, no copy
    double sum = 0;
    for (double v : values) sum += v;
    return values.empty() ? 0.0 : sum / static_cast<double>(values.size());
}

int main() {
    int score = 70;
    add_bonus_copy(score);
    std::cout << "after copy: " << score << '\n';
    add_bonus(score);
    std::cout << "after reference: " << score << '\n';
    const std::vector<double> marks{4.5, 3.0, 5.0, 4.0};
    std::cout << "average: " << average(marks) << '\n';
}
```

```text
after copy: 70
after reference: 80
average: 4.125
```

Guidelines (C++ Core Guidelines F.16):

| Parameter | Use |
| --- | --- |
| Small, cheap to copy (`int`, `double`, small structs), read only | **By value** |
| Larger objects (`std::string`, `std::vector`), read only | **`const T&`** |
| The function must modify the caller's object | **`T&`** (or better, return a new value) |
| The function takes ownership or keeps a copy | By value and `std::move` (lesson 3.3) |

## const and constexpr

- `const` variables can't be changed after initialisation; `const` member functions don't modify the object (lesson 2.3).
- `constexpr` values and functions can be evaluated **at compile time**: `constexpr int max_users = 1000;`, `constexpr int square(int x) { return x * x; }`.
- Make things `const` by default; it documents intent and lets the compiler catch mistakes.

## Common mistakes

- **Uninitialised variables.**
- **Passing large objects by value** for read-only use, copying them needlessly.
- **Integer division surprises** (`7 / 2 == 3`).
- **Returning a reference to a local variable** (it dies when the function returns; lesson 3.1).

## Try it

Write `void normalise(std::string& name)` that trims spaces and capitalises the first letter, and `bool is_valid_email(const std::string& email)`. Explain your parameter choices.

Possible answer: `normalise` takes `std::string&` because it modifies the caller's string (or, often clearer, `std::string normalise(std::string name)` returning a new value); `is_valid_email` takes `const std::string&` (or `std::string_view`, lesson 2.2) because it only reads and shouldn't copy.

## Summary

- Use fundamental and fixed-width types, brace initialisation and `auto`; always initialise.
- References alias existing objects; pass small types by value, large read-only ones by `const&`, modified ones by `&`.
- Use `const` everywhere it applies and `constexpr` for compile-time values.

## Key terms

- **Brace initialisation:** `T x{value}`, which prevents narrowing.
- **Reference:** An alias for an existing object.
- **const reference:** Read-only access without copying.
- **constexpr:** Evaluable at compile time.
- **Narrowing conversion:** A conversion that may lose information.
