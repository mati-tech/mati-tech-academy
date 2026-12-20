---
title: Control flow, functions and overloading
module: 2
position: 1
minutes: 30
objectives:
  - Write functions with default arguments and overloading
  - Use structured bindings and range-based for loops
  - Organise code in headers and source files
skills: [cpp-fundamentals]
sources:
  - title: "cppreference: Statements"
    url: https://en.cppreference.com/w/cpp/language/statements
  - title: "cppreference: Structured binding declaration"
    url: https://en.cppreference.com/w/cpp/language/structured_binding
  - title: "C++ Core Guidelines: Functions"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-functions
---

## Why this matters

Control flow and functions are familiar from other languages, but C++ adds details worth knowing: `switch` fall-through, scoped `if` initialisers, overloading, structured bindings, and the split between declarations in headers and definitions in source files that every multi-file project uses.

## Control flow

```cpp
#include <iostream>
#include <map>
#include <string>
#include <vector>

enum class Level { Beginner, Intermediate, Advanced };     // scoped enum: no implicit int conversion

std::string describe(Level level) {
    switch (level) {
        case Level::Beginner:     return "start here";
        case Level::Intermediate: return "some experience";
        case Level::Advanced:     return "for experts";
    }
    return "unknown";                                       // unreachable, keeps compilers happy
}

int main() {
    std::vector<int> scores{55, 72, 91, 38, 84};
    int passed = 0;
    for (int s : scores) {                                  // range-based for loop
        if (s < 40) continue;
        ++passed;
    }
    std::cout << passed << " of " << scores.size() << " passed\n";

    std::map<std::string, int> stock{{"pens", 12}, {"notebooks", 0}, {"rulers", 5}};
    for (const auto& [item, qty] : stock) {                 // structured binding
        if (qty == 0) std::cout << item << ": out of stock\n";
    }
    if (auto it = stock.find("rulers"); it != stock.end()) { // if with initialiser: 'it' only lives here
        std::cout << "rulers: " << it->second << '\n';
    }
    std::cout << describe(Level::Intermediate) << '\n';
    int countdown = 3;
    while (countdown > 0) std::cout << countdown-- << ' ';
    std::cout << "go!\n";
}
```

```text
4 of 5 passed
notebooks: out of stock
rulers: 5
some experience
3 2 1 go!
```

Notes: in a `switch`, each `case` falls through to the next unless you `return` or `break` (mark intended fall-through with `[[fallthrough]]`); prefer `enum class` over plain `enum`.

## Functions

```cpp
#include <iostream>
#include <string>

double area(double radius) { return 3.14159265 * radius * radius; }        // overloads: same name,
double area(double width, double height) { return width * height; }        // different parameters

std::string greet(const std::string& name, const std::string& greeting = "Hello") {   // default argument
    return greeting + ", " + name + "!";
}

[[nodiscard]] bool save(const std::string& path) {                          // warn if the result is ignored
    return !path.empty();
}

int main() {
    std::cout << area(2.0) << ' ' << area(3.0, 4.0) << '\n';
    std::cout << greet("Dina") << ' ' << greet("Oleg", "Privet") << '\n';
    if (!save("report.txt")) std::cout << "save failed\n";
    else std::cout << "saved\n";
}
```

```text
12.5664 12
Hello, Dina! Privet, Oleg!
saved
```

- **Overloading**: the compiler picks the version matching the argument types.
- **Default arguments** go at the end of the parameter list.
- `[[nodiscard]]` catches ignored error results.
- Prefer returning values (even several, with a `struct` or `std::pair`) over output parameters.

## Headers and source files

```text
// geometry.hpp: declarations
#pragma once
double area(double radius);
double area(double width, double height);

// geometry.cpp: definitions
#include "geometry.hpp"
double area(double radius) { return 3.14159265 * radius * radius; }
double area(double width, double height) { return width * height; }

// main.cpp: use
#include "geometry.hpp"
```

Headers hold declarations (and templates and `inline` functions); each function is **defined once** in a `.cpp` file (the one-definition rule). `#pragma once` (or include guards) prevents double inclusion. Use **namespaces** (`namespace shop { ... }`) to avoid name clashes, and never `using namespace std;` in headers. C++20 **modules** (`import std;`) are gradually replacing headers; compiler support is still maturing.

## Common mistakes

- **Missing `break`** in `switch`.
- **Defining functions in headers** without `inline`, causing linker errors.
- **`using namespace std;` in headers.**
- **Long functions** that do several jobs.

## Try it

Write overloaded `print_price(int kopecks)` and `print_price(double rubles)` functions, and a function `classify(int age)` returning an `enum class AgeGroup` using if/else. Put declarations in a header.

Possible answer: header `pricing.hpp` with `#pragma once`, `enum class AgeGroup { Child, Adult, Senior };`, `void print_price(int kopecks); void print_price(double rubles); AgeGroup classify(int age);`; `pricing.cpp` defines them (`print_price(int)` prints `kopecks / 100` and `kopecks % 100` with two digits; `classify` returns Child under 18, Senior from 65, else Adult); `main.cpp` includes the header.

## Summary

- Use range-based for, structured bindings, `if` with initialisers, `switch` with care and `enum class`.
- Overload functions by parameter types, add default arguments at the end, mark important results `[[nodiscard]]`, and prefer return values.
- Declare in headers with `#pragma once`, define once in `.cpp` files, and organise with namespaces.

## Key terms

- **Overloading:** Several functions with the same name and different parameters.
- **Structured binding:** Unpacking pairs, tuples or structs into names.
- **enum class:** A scoped, strongly typed enumeration.
- **Header file:** A file of declarations included by others.
- **One-definition rule:** Each function or object is defined only once.
