---
title: Lambdas and functional style
module: 4
position: 3
minutes: 25
objectives:
  - Write lambdas with the right captures
  - Store callables with std::function or auto
  - Avoid dangling captures
skills: [cpp-generic-concurrent]
sources:
  - title: "cppreference: Lambda expressions"
    url: https://en.cppreference.com/w/cpp/language/lambda
  - title: "cppreference: std::function"
    url: https://en.cppreference.com/w/cpp/utility/functional/function
---

## Why this matters

Lambdas are small unnamed functions written where they're used. They make algorithms, callbacks, event handlers and thread code readable. The one real danger is **captures**: capturing something by reference that dies before the lambda runs.

## Lambda syntax and captures

```cpp
#include <algorithm>
#include <functional>
#include <iostream>
#include <map>
#include <string>
#include <vector>

auto make_counter() {
    int count = 0;
    return [count]() mutable { return ++count; };        // captures a copy; mutable lets it change
}

auto make_discount(double percent) {
    return [percent](double price) { return price * (1.0 - percent / 100.0); };
}

int main() {
    std::vector<int> scores{72, 45, 91, 60, 88};
    int pass_mark = 60;
    auto passed = std::ranges::count_if(scores, [pass_mark](int s) { return s >= pass_mark; });   // by value
    std::cout << passed << " passed\n";

    int total = 0;
    std::ranges::for_each(scores, [&total](int s) { total += s; });                              // by reference
    std::cout << "total " << total << '\n';

    auto next = make_counter();
    std::cout << next() << next() << next() << '\n';

    std::map<std::string, std::function<double(double)>> pricing{     // different lambdas, one type
        {"none", [](double p) { return p; }},
        {"sale", make_discount(20)},
        {"vip", make_discount(35)},
    };
    for (const auto& [name, rule] : pricing) std::cout << name << ": " << rule(1000) << '\n';

    auto add = [](auto a, auto b) { return a + b; };                      // generic lambda
    std::cout << add(2, 3) << ' ' << add(std::string{"ab"}, "cd") << '\n';
}
```

```text
4 passed
total 356
123
none: 1000
sale: 800
vip: 650
5 abcd
```

Capture options:

| Capture | Meaning |
|---|---|
| `[]` | Nothing |
| `[x]` | Copy of `x` |
| `[&x]` | Reference to `x` |
| `[=]` / `[&]` | Everything used, by copy / by reference (avoid; be explicit) |
| `[this]` | The current object, by pointer |
| `[p = std::move(ptr)]` | Init capture: move or compute a value into the lambda |

## Storing callables

Each lambda has its own unique type. Use `auto` for a local variable and a template parameter (or `std::invocable` concept) when passing one to a function: both have no overhead. Use `std::function<R(Args...)>` when you need to store **different** callables in one place (a map of rules, a list of callbacks); it costs a possible heap allocation and an indirect call.

## Dangling captures

```text
std::function<int()> make_bad() {
    int local = 42;
    return [&local] { return local; };   // BUG: local is destroyed when make_bad returns
}
```

Rule: if a lambda may outlive the current scope (returned, stored, sent to a thread), capture **by value** or move ownership in. Capturing `this` in a stored callback has the same risk if the object is destroyed first.

## Common mistakes

- **Capturing by reference in lambdas that outlive the scope.**
- **`[=]` or `[&]` by default**, hiding what's captured.
- **Using `std::function` everywhere** where `auto` or a template would do.
- **Forgetting `mutable`** when the lambda changes its own copy.

## Try it

Write `make_multiplier(int factor)` returning a lambda, and use it with `std::ranges::transform` to triple a vector.

Possible answer:

```text
auto make_multiplier(int factor) { return [factor](int x) { return x * factor; }; }
std::vector<int> v{1, 2, 3}, out(v.size());
std::ranges::transform(v, out.begin(), make_multiplier(3));   // out = {3, 6, 9}
```

## Summary

- Lambdas define functions inline; captures copy (`[x]`) or reference (`[&x]`) surrounding variables.
- Use `auto`/templates for zero-cost callables and `std::function` to store different ones together.
- Capture by value whenever the lambda can outlive the scope.

## Key terms

- **Lambda:** An unnamed function object written inline.
- **Capture:** How a lambda takes variables from its surrounding scope.
- **Closure:** The object a lambda expression creates.
- **Generic lambda:** A lambda with `auto` parameters.
- **std::function:** A type-erased wrapper for any callable with a given signature.
