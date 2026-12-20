---
title: Inheritance and polymorphism
module: 5
position: 2
minutes: 30
objectives:
  - Define interfaces with virtual functions
  - Use override, final and virtual destructors correctly
  - Choose between inheritance, composition and std::variant
skills: [cpp-fundamentals]
sources:
  - title: "cppreference: Virtual functions"
    url: https://en.cppreference.com/w/cpp/language/virtual
  - title: "cppreference: std::variant"
    url: https://en.cppreference.com/w/cpp/utility/variant
  - title: "C++ Core Guidelines: Class hierarchies"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-hier
---

## Why this matters

**Run-time polymorphism** lets code work with "any payment method" or "any shape" through one interface, choosing the real behaviour while the program runs. It's how plugins, GUI widgets and device drivers are built. C++ also offers a value-based alternative, `std::variant`, that is often simpler and faster when the set of types is fixed.

## Virtual functions

```cpp
#include <iostream>
#include <memory>
#include <string>
#include <vector>

class PaymentMethod {                                     // an interface: pure virtual functions
public:
    virtual ~PaymentMethod() = default;                   // virtual destructor: essential
    [[nodiscard]] virtual std::string name() const = 0;
    [[nodiscard]] virtual double fee(double amount) const = 0;
};

class Card final : public PaymentMethod {
public:
    std::string name() const override { return "card"; }
    double fee(double amount) const override { return amount * 0.015; }
};

class BankTransfer final : public PaymentMethod {
public:
    std::string name() const override { return "transfer"; }
    double fee(double) const override { return 25.0; }   // flat fee
};

class Wallet final : public PaymentMethod {
public:
    explicit Wallet(double cashback) : cashback_(cashback) {}
    std::string name() const override { return "wallet"; }
    double fee(double amount) const override { return -amount * cashback_; }
private:
    double cashback_;
};

void checkout(const PaymentMethod& method, double amount) {   // works with any PaymentMethod
    std::cout << method.name() << ": pay " << amount + method.fee(amount) << '\n';
}

int main() {
    std::vector<std::unique_ptr<PaymentMethod>> methods;
    methods.push_back(std::make_unique<Card>());
    methods.push_back(std::make_unique<BankTransfer>());
    methods.push_back(std::make_unique<Wallet>(0.01));
    for (const auto& m : methods) checkout(*m, 2000);
}
```

```text
card: pay 2030
transfer: pay 2025
wallet: pay 1980
```

Key rules:

- A base class used polymorphically needs a **virtual destructor**, or deleting through a base pointer is undefined behaviour.
- Mark every overriding function **`override`**: the compiler then catches signature typos.
- Use **`final`** on classes not meant to be extended.
- Hold polymorphic objects by **pointer or reference** (usually `std::unique_ptr<Base>`). Copying into a `Base` value **slices** off the derived part.

A virtual call goes through a **vtable** pointer: a small cost, plus it blocks inlining.

## Value-based polymorphism with std::variant

```cpp
#include <iostream>
#include <numbers>
#include <variant>
#include <vector>

struct Circle { double r; };
struct Rect { double w, h; };
struct Triangle { double base, height; };
using Shape = std::variant<Circle, Rect, Triangle>;

template <class... Fs> struct overloaded : Fs... { using Fs::operator()...; };

double area(const Shape& s) {
    return std::visit(overloaded{
        [](const Circle& c) { return std::numbers::pi * c.r * c.r; },
        [](const Rect& r) { return r.w * r.h; },
        [](const Triangle& t) { return 0.5 * t.base * t.height; },
    }, s);                                           // compile error if a type is not handled
}

int main() {
    std::vector<Shape> shapes{Circle{1}, Rect{2, 3}, Triangle{4, 5}};
    double total = 0;
    for (const Shape& s : shapes) total += area(s);
    std::cout << "total area " << total << '\n';
}
```

```text
total area 19.1416
```

No heap allocation, no pointers, and the compiler checks that every case is handled.

## Choosing

| Use | When |
|---|---|
| Virtual functions | The set of types is open (plugins, users add new ones) |
| `std::variant` | The set of types is closed and known; you add operations more often than types |
| Composition | You want to reuse behaviour: "has a" rather than "is a" |
| Templates | The type is known at compile time and speed matters |

Prefer shallow hierarchies. Deep inheritance trees are hard to change.

## Common mistakes

- **Missing virtual destructor** in a polymorphic base.
- **Forgetting `override`**, so a typo creates a new function instead of overriding.
- **Slicing** by storing derived objects in `std::vector<Base>`.
- **Inheritance for code reuse** where composition fits.
- **Calling virtual functions from constructors**, which doesn't dispatch to the derived class.

## Try it

Add a `Crypto` payment method with a 2% fee and a minimum fee of 50, and run `checkout` with 1000.

Possible answer:

```text
class Crypto final : public PaymentMethod {
public:
    std::string name() const override { return "crypto"; }
    double fee(double amount) const override { return std::max(50.0, amount * 0.02); }
};
// checkout(Crypto{}, 1000) prints "crypto: pay 1050"
```

## Summary

- Virtual functions give open run-time polymorphism; use virtual destructors, `override` and smart pointers.
- `std::variant` with `std::visit` is a safe, allocation-free choice for a closed set of types.
- Prefer composition and shallow hierarchies.

## Key terms

- **Virtual function:** A member function chosen at run time by the object's real type.
- **Pure virtual:** A virtual function with no implementation (`= 0`), making the class abstract.
- **vtable:** The table of function pointers used for virtual dispatch.
- **Slicing:** Losing the derived part when copying into a base object.
- **std::variant:** A type-safe union of a fixed set of types.
