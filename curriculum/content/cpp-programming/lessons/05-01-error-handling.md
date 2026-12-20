---
title: Error handling
module: 5
position: 1
minutes: 30
objectives:
  - Use exceptions for exceptional failures
  - Return std::optional and std::expected for expected failures
  - Give functions exception-safety guarantees
skills: [cpp-resource-management]
sources:
  - title: "cppreference: Exceptions"
    url: https://en.cppreference.com/w/cpp/language/exceptions
  - title: "cppreference: std::expected"
    url: https://en.cppreference.com/w/cpp/utility/expected
  - title: "C++ Core Guidelines: Error handling"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-errors
---

## Why this matters

Every real program meets bad input, missing files and network failures. C++ offers three main tools, and good code picks the right one: **exceptions** for failures the caller can't reasonably expect, **`std::optional`** for "no value" and **`std::expected`** (C++23) for failures with a reason that the caller should handle.

## Three ways to report failure

```cpp
#include <charconv>
#include <expected>
#include <iostream>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

enum class ParseError { empty, not_a_number, out_of_range };

std::string_view describe(ParseError e) {
    switch (e) {
        case ParseError::empty: return "empty input";
        case ParseError::not_a_number: return "not a number";
        case ParseError::out_of_range: return "age must be 0-150";
    }
    return "unknown";
}

std::expected<int, ParseError> parse_age(std::string_view text) {       // failure is normal here
    if (text.empty()) return std::unexpected(ParseError::empty);
    int value = 0;
    auto [ptr, ec] = std::from_chars(text.data(), text.data() + text.size(), value);
    if (ec != std::errc{} || ptr != text.data() + text.size()) return std::unexpected(ParseError::not_a_number);
    if (value < 0 || value > 150) return std::unexpected(ParseError::out_of_range);
    return value;
}

std::optional<std::size_t> find_user(const std::vector<std::string>& users, std::string_view name) {
    for (std::size_t i = 0; i < users.size(); ++i)
        if (users[i] == name) return i;
    return std::nullopt;                                                   // "not found" is not an error
}

double account_balance(int id) {
    if (id <= 0) throw std::invalid_argument("account id must be positive");   // a programming/contract error
    return 1500.0;
}

int main() {
    for (std::string_view input : {"34", "", "abc", "200"}) {
        auto age = parse_age(input);
        if (age) std::cout << "age " << *age << '\n';
        else     std::cout << "error: " << describe(age.error()) << '\n';
    }
    std::vector<std::string> users{"anna", "oleg"};
    std::cout << "oleg at " << find_user(users, "oleg").value_or(99) << ", ivan at "
              << find_user(users, "ivan").value_or(99) << '\n';
    try {
        account_balance(-1);
    } catch (const std::invalid_argument& e) {
        std::cout << "caught: " << e.what() << '\n';
    }
}
```

```text
age 34
error: empty input
error: not a number
error: age must be 0-150
oleg at 1, ivan at 99
caught: account id must be positive
```

## Which to use

| Situation | Tool |
|---|---|
| A value may legitimately be absent | `std::optional<T>` |
| Failure is common and the caller should handle the reason (parsing, validation) | `std::expected<T, E>` |
| Failure is rare, can't be handled locally, or happens in a constructor | Exception |
| A bug (broken invariant) | `assert` or contract check; fix the code |

Exceptions cost almost nothing when not thrown but are slow when thrown, so don't use them for normal control flow. Some domains (games, embedded, some Google code) disable exceptions; there `std::expected` and error codes are the norm.

## Exception safety

Thanks to RAII, destructors run while an exception unwinds the stack, so resources are freed. Functions give one of three guarantees:

- **No-throw** (`noexcept`): never fails. Destructors, moves and swaps should be like this.
- **Strong**: on failure, state is unchanged (commit-or-rollback). Achieve it by doing the work on a copy, then swapping.
- **Basic**: on failure, no leaks and objects are still valid, but state may have changed.

Catch exceptions **by const reference**, catch only where you can do something useful (log, retry, show a message), and never let an exception escape a destructor.

## Common mistakes

- **Exceptions for expected outcomes** like "user not found".
- **Ignoring errors**: mark functions returning `std::expected` `[[nodiscard]]`.
- **Catching by value** (slicing) or `catch (...)` that silently swallows errors.
- **Calling `.value()` or `*` without checking** on optional/expected.
- **Throwing from destructors.**

## Try it

Write `std::expected<double, std::string> safe_divide(double a, double b)` that fails for `b == 0`, and print both outcomes.

Possible answer:

```text
std::expected<double, std::string> safe_divide(double a, double b) {
    if (b == 0) return std::unexpected("division by zero");
    return a / b;
}
auto r = safe_divide(1, 0);
std::cout << (r ? std::to_string(*r) : r.error()) << '\n';
```

## Summary

- Use `std::optional` for absence, `std::expected` for expected failures with reasons, exceptions for exceptional ones.
- RAII makes exceptions safe; aim for strong or no-throw guarantees in key operations.
- Always check results and catch by const reference.

## Key terms

- **Exception:** An object thrown to signal failure, caught by `try`/`catch`.
- **Stack unwinding:** Destroying local objects while an exception propagates.
- **std::optional:** A value that may be absent.
- **std::expected:** A value or an error.
- **Exception-safety guarantee:** What a function promises about state when it fails.
