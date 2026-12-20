---
title: Templates and concepts
module: 4
position: 1
minutes: 30
objectives:
  - Write function and class templates
  - Constrain templates with concepts
  - Read template error messages
skills: [cpp-generic-concurrent]
sources:
  - title: "cppreference: Templates"
    url: https://en.cppreference.com/w/cpp/language/templates
  - title: "cppreference: Constraints and concepts"
    url: https://en.cppreference.com/w/cpp/language/constraints
  - title: "cppreference: Concepts library"
    url: https://en.cppreference.com/w/cpp/concepts
---

## Why this matters

Templates let you write code once and use it with many types, with no run-time cost: the compiler generates a specialised version for each type. The whole standard library (`std::vector<T>`, `std::sort`, `std::unique_ptr<T>`) is built on them. **Concepts** (C++20) make templates readable and produce clear errors when used with the wrong type.

## Function templates

```cpp
#include <concepts>
#include <iostream>
#include <string>
#include <vector>

template <typename T>
T largest(const std::vector<T>& values) {               // works for any T with < and copy
    T best = values.at(0);
    for (const T& v : values)
        if (best < v) best = v;
    return best;
}

template <typename T>
concept Number = std::integral<T> || std::floating_point<T>;

template <Number T>                                      // constrained: only numbers allowed
T average(const std::vector<T>& values) {
    T sum{};
    for (T v : values) sum += v;
    return values.empty() ? T{} : sum / static_cast<T>(values.size());
}

auto clamp_to(Number auto value, Number auto low, Number auto high) {   // abbreviated template syntax
    return value < low ? low : (value > high ? high : value);
}

int main() {
    std::cout << largest(std::vector<int>{3, 9, 4}) << ' '
              << largest(std::vector<std::string>{"pear", "apple", "zebra"}) << '\n';
    std::cout << average(std::vector<double>{4.5, 3.0, 5.0}) << ' ' << average(std::vector<int>{7, 8}) << '\n';
    std::cout << clamp_to(120, 0, 100) << ' ' << clamp_to(-2.5, 0.0, 1.0) << '\n';
    // average(std::vector<std::string>{"a"});  // error: constraints not satisfied (std::string is not a Number)
}
```

```text
9 zebra
4.16667 7
100 0
```

The compiler deduces `T` from the arguments. Note `average` of `{7, 8}` with `int` gives 7 (integer division): templates do exactly what the operations mean for each type.

## Class templates

```cpp
#include <iostream>
#include <optional>
#include <string>
#include <vector>

template <typename T, std::size_t Capacity>
class RingBuffer {                                       // keeps the last Capacity items
public:
    void push(T value) {
        if (data_.size() < Capacity) data_.push_back(std::move(value));
        else { data_[next_] = std::move(value); next_ = (next_ + 1) % Capacity; }
    }
    [[nodiscard]] std::optional<T> oldest() const {
        if (data_.empty()) return std::nullopt;
        return data_.size() < Capacity ? data_.front() : data_[next_];
    }
    [[nodiscard]] std::size_t size() const { return data_.size(); }
private:
    std::vector<T> data_;
    std::size_t next_ = 0;
};

int main() {
    RingBuffer<std::string, 3> recent;
    for (const char* event : {"login", "view", "add_to_cart", "checkout"}) recent.push(event);
    std::cout << recent.size() << " kept, oldest: " << recent.oldest().value_or("none") << '\n';
    RingBuffer<double, 2> temps;
    std::cout << "empty: " << (temps.oldest().has_value() ? "no" : "yes") << '\n';
}
```

```text
3 kept, oldest: view
empty: yes
```

Templates have **type parameters** (`T`) and **non-type parameters** (`Capacity`). Template definitions usually live in **headers**, because the compiler needs the full code to generate each version.

## Concepts

A **concept** names requirements on a type. The standard library provides many (`std::integral`, `std::floating_point`, `std::copyable`, `std::totally_ordered`, `std::ranges::range`, `std::invocable`), and you can define your own with `requires`:

```text
template <typename T>
concept HasArea = requires(const T& shape) {
    { shape.area() } -> std::convertible_to<double>;
};

double total_area(const std::vector<Circle>& shapes) requires HasArea<Circle>;
```

Without concepts, using a template with the wrong type produces long errors deep inside library code; with concepts the error says which requirement failed.

## Reading template errors

Find the first error, look for your own file and line ("required from here"), and read "constraints not satisfied" messages. Clang often gives clearer messages than GCC.

## Common mistakes

- **Templates for code used with one type only** (premature generality).
- **Template definitions in `.cpp` files**, causing linker errors.
- **No constraints**, leading to incomprehensible errors.
- **Assuming generic code behaves identically** for every type (integer vs floating division).

## Try it

Write a function template `count_if_greater(const std::vector<T>&, T threshold)` constrained with `std::totally_ordered<T>`, and test it with `int` and `std::string`.

Possible answer:

```text
template <std::totally_ordered T>
std::size_t count_if_greater(const std::vector<T>& values, const T& threshold) {
    std::size_t n = 0;
    for (const auto& v : values) if (v > threshold) ++n;
    return n;
}
// count_if_greater(std::vector<int>{1, 5, 9}, 4) == 2
// count_if_greater(std::vector<std::string>{"apple", "pear"}, std::string{"banana"}) == 1
```

## Summary

- Templates generate type-specific code at compile time with no run-time cost; definitions go in headers.
- Class templates take type and non-type parameters; the standard library is built on them.
- Concepts constrain templates and give clear errors; use standard concepts or define your own with `requires`.

## Key terms

- **Template:** Code parameterised by types or values.
- **Template argument deduction:** The compiler working out template parameters from arguments.
- **Concept:** A named set of requirements on a type.
- **requires clause:** Syntax expressing constraints.
- **Instantiation:** Generating code for specific template arguments.
