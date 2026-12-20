---
title: Strings, vectors and std::format
module: 2
position: 2
minutes: 30
objectives:
  - Use std::string, std::string_view and std::format
  - Store data in std::vector, std::array and std::span
  - Read input and write output safely
skills: [cpp-fundamentals]
sources:
  - title: "cppreference: std::vector"
    url: https://en.cppreference.com/w/cpp/container/vector
  - title: "cppreference: std::format"
    url: https://en.cppreference.com/w/cpp/utility/format/format
  - title: "cppreference: std::string_view"
    url: https://en.cppreference.com/w/cpp/string/basic_string_view
---

## Why this matters

Most bugs in old C and C++ code come from raw character arrays and manually sized buffers. Modern C++ replaces them with `std::string` and `std::vector`, which manage their own memory, grow as needed and know their size. With `std::format` you get safe, Python-like formatting. These types are the bread and butter of everyday C++.

## Strings

```cpp
#include <format>
#include <iostream>
#include <string>
#include <string_view>

bool starts_with_upper(std::string_view s) {            // view: no copy, accepts literals and strings
    return !s.empty() && s[0] >= 'A' && s[0] <= 'Z';
}

int main() {
    std::string name = "Dina";
    name += " Karimova";                                 // grows automatically
    std::cout << name << " has " << name.size() << " characters\n";
    std::cout << "first name: " << name.substr(0, name.find(' ')) << '\n';
    std::cout << std::boolalpha << starts_with_upper(name) << ' ' << starts_with_upper("oleg") << '\n';

    double total = 1234.5;
    int items = 3;
    std::cout << std::format("{} bought {} items for {:.2f} rubles\n", name, items, total);
    std::cout << std::format("|{:<10}|{:>8}|{:^7}|\n", "item", "price", "qty");
    std::cout << std::format("|{:<10}|{:>8.2f}|{:^7}|\n", "notebook", 89.9, 2);
}
```

```text
Dina Karimova has 13 characters
first name: Dina
true false
Dina Karimova bought 3 items for 1234.50 rubles
|item      |   price|  qty  |
|notebook  |   89.90|   2   |
```

- `std::string` owns its characters; `std::string_view` is a cheap read-only view (great for parameters) but must not outlive the string it views.
- `std::format` (C++20) uses `{}` placeholders with format specs (`:.2f`, `:>8`); C++23 adds `std::print`/`std::println` to print directly (newer compilers only).
- Text is bytes in UTF-8; `size()` counts bytes, not letters ("Дина" is 8 bytes). Use libraries such as ICU for full Unicode processing.

## Vectors and other sequences

```cpp
#include <algorithm>
#include <array>
#include <format>
#include <iostream>
#include <numeric>
#include <span>
#include <vector>

double average(std::span<const double> values) {         // accepts vectors, arrays, C arrays
    if (values.empty()) return 0.0;
    return std::accumulate(values.begin(), values.end(), 0.0) / static_cast<double>(values.size());
}

int main() {
    std::vector<double> temps{-3.5, -1.0, 2.5};
    temps.push_back(4.0);                                 // grows
    temps.insert(temps.begin(), -6.0);
    std::cout << std::format("{} readings, average {:.2f}\n", temps.size(), average(temps));
    std::ranges::sort(temps);
    std::cout << std::format("min {} max {}\n", temps.front(), temps.back());

    std::array<int, 7> daily_orders{12, 15, 9, 20, 18, 7, 5};   // fixed size, on the stack
    std::cout << std::format("week total {}\n", std::accumulate(daily_orders.begin(), daily_orders.end(), 0));

    try {
        std::cout << temps.at(10) << '\n';               // at() checks bounds and throws
    } catch (const std::out_of_range& e) {
        std::cout << "bounds error caught\n";
    }
    // temps[10] would be undefined behaviour: no check
}
```

```text
5 readings, average -0.80
min -6 max 4
week total 86
bounds error caught
```

| Type | Size | Use |
| --- | --- | --- |
| `std::vector<T>` | Dynamic | Default choice for sequences |
| `std::array<T, N>` | Fixed at compile time | Small fixed collections |
| `std::span<T>` | View (doesn't own) | Function parameters accepting any contiguous sequence |
| C arrays `T[N]` | Fixed | Avoid in new code |

Call `reserve(n)` when you know roughly how many elements you'll add, to avoid repeated reallocation.

## Input

```text
std::string line;
while (std::getline(std::cin, line)) {           // read whole lines
    int value{};
    if (auto [ptr, ec] = std::from_chars(line.data(), line.data() + line.size(), value); ec == std::errc{}) {
        // use value
    } else {
        std::cerr << "not a number: " << line << '\n';
    }
}
```

`std::getline` reads lines; `std::from_chars` (or `std::stoi` with exception handling) parses numbers safely; check every conversion.

## Common mistakes

- **`char*` and C arrays** instead of `std::string` and `std::vector`.
- **`operator[]` out of bounds** (undefined behaviour); use `at()` while learning, or sanitizers.
- **`string_view` outliving its string.**
- **Assuming `size()` counts letters** in UTF-8 text.

## Try it

Read lines of `name,score` from standard input, skip invalid lines with a message, store results in a `std::vector` of structs, and print a sorted table with `std::format`.

Possible answer: define `struct Result { std::string name; int score; };`; loop with `std::getline`, split at `line.find(',')`, parse the score with `std::from_chars`, push valid results into `std::vector<Result>`; `std::ranges::sort(results, std::greater{}, &Result::score)`; print each with `std::format("{:<12}{:>5}\n", r.name, r.score)`.

## Summary

- Use `std::string` (owning) and `std::string_view` (non-owning view); format with `std::format`.
- Use `std::vector` by default, `std::array` for fixed sizes, `std::span` for parameters; `at()` checks bounds.
- Read input with `getline` and parse numbers with checked conversions.

## Key terms

- **std::string:** An owning, growable string.
- **std::string_view:** A non-owning read-only view of characters.
- **std::vector:** A dynamic array managing its own memory.
- **std::span:** A non-owning view of a contiguous sequence.
- **std::format:** Type-safe string formatting.
