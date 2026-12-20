---
title: Classes and RAII
module: 2
position: 3
minutes: 30
objectives:
  - Write classes with constructors, members and invariants
  - Use destructors and RAII to manage resources
  - Apply access control and the rule of zero
skills: [cpp-fundamentals, cpp-resource-management]
sources:
  - title: "cppreference: RAII"
    url: https://en.cppreference.com/w/cpp/language/raii
  - title: "C++ Core Guidelines: Classes and class hierarchies"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-class
  - title: "cppreference: Constructors and member initializer lists"
    url: https://en.cppreference.com/w/cpp/language/constructor
---

## Why this matters

Classes let you create types that keep their data valid. In C++ they do something more: an object's **destructor** runs automatically when it goes out of scope, which lets you tie resources (memory, files, locks, network connections) to object lifetime. This idea, **RAII** (Resource Acquisition Is Initialisation), is the single most important pattern in C++: it's how you avoid leaks without a garbage collector.

## A class with an invariant

```cpp
#include <format>
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>

class BankAccount {
public:
    BankAccount(std::string owner, long long opening_kopecks)
        : owner_{std::move(owner)}, balance_{opening_kopecks} {       // member initialiser list
        if (balance_ < 0) throw std::invalid_argument("opening balance can't be negative");
    }

    void deposit(long long kopecks) {
        if (kopecks <= 0) throw std::invalid_argument("deposit must be positive");
        balance_ += kopecks;
    }

    bool withdraw(long long kopecks) {
        if (kopecks <= 0 || kopecks > balance_) return false;          // invariant: balance never negative
        balance_ -= kopecks;
        return true;
    }

    [[nodiscard]] long long balance() const { return balance_; }      // const: doesn't change the object
    [[nodiscard]] const std::string& owner() const { return owner_; }

private:
    std::string owner_;
    long long balance_;                                                // money in kopecks, not double
};

int main() {
    BankAccount acc{"Amir", 100'000};
    acc.deposit(50'000);
    std::cout << std::boolalpha << acc.withdraw(500'000) << ' ' << acc.withdraw(20'000) << '\n';
    std::cout << std::format("{}: {}.{:02} rubles\n", acc.owner(), acc.balance() / 100, acc.balance() % 100);
    try {
        BankAccount bad{"Oleg", -1};
    } catch (const std::invalid_argument& e) {
        std::cout << "error: " << e.what() << '\n';
    }
}
```

```text
false true
Amir: 1300.00 rubles
error: opening balance can't be negative
```

- `public` members form the interface; `private` data protects the **invariant** (balance never negative). `struct` is the same as `class` but public by default; use it for plain data.
- Initialise members in the **initialiser list**; the constructor throws if it can't create a valid object.
- `const` member functions promise not to modify the object, so they can be called on `const` objects.

## RAII: resources tied to lifetime

```cpp
#include <cstdio>
#include <iostream>
#include <stdexcept>
#include <string>

class File {                                     // owns a C FILE* and always closes it
public:
    File(const std::string& path, const char* mode) : f_{std::fopen(path.c_str(), mode)} {
        if (!f_) throw std::runtime_error("cannot open " + path);
        std::cout << "opened " << path << '\n';
    }
    ~File() { std::fclose(f_); std::cout << "closed\n"; }     // destructor: runs automatically
    File(const File&) = delete;                                 // not copyable: one owner
    File& operator=(const File&) = delete;
    void write(const std::string& text) { std::fputs(text.c_str(), f_); }
private:
    std::FILE* f_;
};

void save_report(bool fail) {
    File out{"/tmp/report.txt", "w"};
    out.write("total: 42\n");
    if (fail) throw std::runtime_error("something went wrong");
    out.write("ok\n");
}                                                             // 'out' destroyed here: file closed

int main() {
    save_report(false);
    try {
        save_report(true);
    } catch (const std::exception& e) {
        std::cout << "caught: " << e.what() << '\n';          // file was still closed before we got here
    }
}
```

```text
opened /tmp/report.txt
closed
opened /tmp/report.txt
closed
caught: something went wrong
```

Even when an exception leaves the function early, the destructor runs and the file closes. The standard library uses RAII everywhere: `std::string` and `std::vector` free memory, `std::ifstream` closes files, `std::lock_guard` releases locks, smart pointers delete objects (lesson 3.2). In practice you'd use `std::ofstream` rather than writing a `File` class; the example shows the mechanism.

## The rule of zero

If your class's members already manage themselves (`std::string`, `std::vector`, smart pointers), **don't write** a destructor, copy or move operations: the compiler-generated ones do the right thing. That's the **rule of zero**, and it covers most classes. Only types that directly own a raw resource (like `File` above) need custom ones (lesson 3.3).

## Common mistakes

- **Public data** that breaks invariants.
- **Manual cleanup calls** (`close()`, `delete`) that are skipped when exceptions happen.
- **Writing destructors and copy operations** when members already manage resources.
- **Using `double` for money.**

## Try it

Write a class `Temperature` that stores Kelvin internally, can't go below 0 K (throw on invalid input), and offers `celsius()` and `set_celsius(double)`. Which members are `const`?

Possible answer: private `double kelvin_`; constructor `explicit Temperature(double kelvin)` throws `std::invalid_argument` if `kelvin < 0`; `double celsius() const { return kelvin_ - 273.15; }` (const: only reads); `void set_celsius(double c)` checks `c + 273.15 >= 0` before assigning (not const: modifies); no destructor or copy operations needed (rule of zero).

## Summary

- Classes protect invariants with private data, constructors that validate, and const member functions.
- RAII ties resources to object lifetime: destructors release them automatically, even during exceptions.
- Follow the rule of zero: build classes from members that manage themselves.

## Key terms

- **Class invariant:** A condition that always holds for a valid object.
- **Constructor / destructor:** Functions run when an object is created / destroyed.
- **RAII:** Resource Acquisition Is Initialisation.
- **Initialiser list:** Syntax for initialising members in a constructor.
- **Rule of zero:** Don't write special member functions when members handle resources.
