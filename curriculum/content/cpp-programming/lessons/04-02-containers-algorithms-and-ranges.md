---
title: Containers, algorithms and ranges
module: 4
position: 2
minutes: 30
objectives:
  - Choose the right standard container
  - Use standard algorithms instead of hand-written loops
  - Compose ranges and views
skills: [cpp-generic-concurrent]
sources:
  - title: "cppreference: Containers library"
    url: https://en.cppreference.com/w/cpp/container
  - title: "cppreference: Algorithms library"
    url: https://en.cppreference.com/w/cpp/algorithm
  - title: "cppreference: Ranges library"
    url: https://en.cppreference.com/w/cpp/ranges
---

## Why this matters

The standard library gives you well-tested, fast containers and over a hundred algorithms. Using them makes code shorter, clearer about intent ("find", "sort", "count") and usually faster than hand-written loops. C++20 **ranges** let you pass whole containers and chain operations into pipelines.

## Choosing a container

| Container | Use when | Notes |
|---|---|---|
| `std::vector` | Default choice | Contiguous, cache-friendly, fast append |
| `std::array` | Fixed size known at compile time | No heap allocation |
| `std::unordered_map` | Fast lookup by key | Average O(1), no order |
| `std::map` | Keys in sorted order, range queries | O(log n), tree |
| `std::set` / `std::unordered_set` | Unique values | Same trade-off as maps |
| `std::deque` | Push and pop at both ends | Not contiguous |
| `std::list` | Rarely | Poor cache behaviour; splicing only |

Start with `std::vector`; measure before choosing something else.

## Algorithms and ranges

```cpp
#include <algorithm>
#include <iostream>
#include <map>
#include <numeric>
#include <ranges>
#include <string>
#include <vector>

struct Order { std::string city; double total; bool paid; };

int main() {
    std::vector<Order> orders{{"Kazan", 1200, true}, {"Moscow", 3400, true}, {"Kazan", 800, false},
                              {"Perm", 2100, true}, {"Moscow", 950, true}};

    auto paid = std::ranges::count_if(orders, &Order::paid);                 // projection: a member pointer
    double revenue = std::accumulate(orders.begin(), orders.end(), 0.0,
        [](double sum, const Order& o) { return o.paid ? sum + o.total : sum; });
    std::cout << paid << " paid, revenue " << revenue << '\n';

    std::ranges::sort(orders, std::ranges::greater{}, &Order::total);        // sort by total, descending
    std::cout << "largest: " << orders.front().city << ' ' << orders.front().total << '\n';

    auto big_paid = orders
        | std::views::filter([](const Order& o) { return o.paid && o.total > 1000; })
        | std::views::transform(&Order::city);                               // lazy pipeline, no copies
    for (const std::string& city : big_paid) std::cout << city << ' ';
    std::cout << '\n';

    std::map<std::string, double> by_city;                                   // sorted keys
    for (const Order& o : orders) by_city[o.city] += o.total;
    for (const auto& [city, total] : by_city) std::cout << city << '=' << total << ' ';
    std::cout << '\n';

    auto it = std::ranges::find(orders, "Perm", &Order::city);
    std::cout << (it != orders.end() ? "found Perm" : "no Perm") << '\n';
}
```

```text
4 paid, revenue 7650
largest: Moscow 3400
Moscow Perm Kazan 
Kazan=2000 Moscow=4350 Perm=2100 
found Perm
```

Points to notice:

- **Projections** (`&Order::total`) let algorithms work on one member without writing a lambda.
- **Views** (`std::views::filter`, `transform`, `take`, `reverse`) are lazy: they compute elements as you iterate, without building intermediate vectors.
- **Structured bindings** (`auto [city, total]`) unpack pairs and structs.

## Iterator invalidation

Changing a container can **invalidate** iterators, pointers and references into it. Adding to a `std::vector` may reallocate and invalidate all of them; erasing invalidates those at or after the erased element. The classic bug is erasing inside a range-for loop. Use `std::erase_if(v, predicate)` (C++20) instead.

## Common mistakes

- **Reaching for `std::list` or `std::map` by habit** when `std::vector` would be faster.
- **Hand-written loops** for find, count, sort and min/max.
- **Using `map[key]` to check existence**: it inserts a default value. Use `contains` or `find`.
- **Modifying a container while iterating** over it.
- **Keeping a view after its source container is destroyed** (dangling).

## Try it

Given `std::vector<int> v{5, 3, 8, 1, 9, 2}`, print the squares of the even numbers, in ascending order of the original values, using ranges.

Possible answer:

```text
std::ranges::sort(v);
for (int x : v | std::views::filter([](int n) { return n % 2 == 0; })
               | std::views::transform([](int n) { return n * n; }))
    std::cout << x << ' ';      // 4 64
```

## Summary

- `std::vector` is the default container; choose others for specific lookup or ordering needs.
- Standard algorithms state intent and avoid bugs; ranges accept whole containers and projections.
- Views build lazy pipelines; watch iterator invalidation and dangling views.

## Key terms

- **Container:** A standard library data structure holding elements.
- **Algorithm:** A generic function over ranges, such as `sort` or `find`.
- **Range:** Anything with a begin and an end.
- **View:** A lazy, cheap-to-copy range adaptor.
- **Projection:** A function applied to elements before an algorithm compares them.
- **Iterator invalidation:** Iterators becoming unusable after the container changes.
