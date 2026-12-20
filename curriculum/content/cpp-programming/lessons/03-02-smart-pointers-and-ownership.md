---
title: Smart pointers and ownership
module: 3
position: 2
minutes: 30
objectives:
  - Express ownership with std::unique_ptr
  - Share ownership with std::shared_ptr and std::weak_ptr
  - Choose between values, references and smart pointers
skills: [cpp-resource-management]
sources:
  - title: "cppreference: std::unique_ptr"
    url: https://en.cppreference.com/w/cpp/memory/unique_ptr
  - title: "cppreference: std::shared_ptr"
    url: https://en.cppreference.com/w/cpp/memory/shared_ptr
  - title: "C++ Core Guidelines: Resource management"
    url: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-resource
---

## Why this matters

Sometimes objects must live on the heap: their size isn't known at compile time, they're polymorphic (lesson 5.2), or they must outlive the scope that created them. **Smart pointers** are RAII objects that own heap objects and delete them automatically. They make ownership visible in the type: you can see who's responsible for an object just by reading the code.

## std::unique_ptr: one owner

```cpp
#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>

struct Sensor {
    std::string id;
    explicit Sensor(std::string i) : id{std::move(i)} { std::cout << "create " << id << '\n'; }
    ~Sensor() { std::cout << "destroy " << id << '\n'; }
    double read() const { return 21.5; }
};

std::unique_ptr<Sensor> make_sensor(const std::string& id) {
    return std::make_unique<Sensor>(id);                 // returned by move: ownership transferred
}

int main() {
    auto a = make_sensor("A");
    std::cout << a->id << " reads " << a->read() << '\n';

    // auto copy = a;                                    // error: unique_ptr can't be copied
    std::unique_ptr<Sensor> b = std::move(a);            // ownership moves to b; a becomes null
    std::cout << "a is " << (a ? "set" : "empty") << ", b owns " << b->id << '\n';

    std::vector<std::unique_ptr<Sensor>> sensors;
    sensors.push_back(make_sensor("B"));
    sensors.push_back(std::move(b));
    std::cout << sensors.size() << " sensors in the vector\n";
}                                                         // vector destroyed: B and A deleted
```

```text
create A
A reads 21.5
a is empty, b owns A
create B
2 sensors in the vector
destroy B
destroy A
```

`unique_ptr` has zero overhead compared with a raw pointer, can't be copied (only moved), and deletes the object when it's destroyed. Create it with `std::make_unique`.

## std::shared_ptr: shared ownership

`std::shared_ptr` keeps a **reference count**; the object is deleted when the last `shared_ptr` to it goes away. Use it only when ownership is genuinely shared (for example a cache entry used by several requests), because it costs an atomic counter and makes lifetimes harder to reason about.

```cpp
#include <iostream>
#include <memory>
#include <string>

struct Config { std::string name; ~Config() { std::cout << "config freed\n"; } };

int main() {
    std::weak_ptr<Config> observer;
    {
        auto cfg = std::make_shared<Config>(Config{"production"});
        auto copy = cfg;                                   // count = 2
        observer = cfg;                                    // weak_ptr doesn't increase the count
        std::cout << "use count: " << cfg.use_count() << '\n';
        if (auto locked = observer.lock()) std::cout << "observer sees " << locked->name << '\n';
    }                                                      // both shared_ptrs gone -> freed
    std::cout << "expired: " << std::boolalpha << observer.expired() << '\n';
}
```

```text
config freed
use count: 2
observer sees production
config freed
expired: true
```

(The extra "config freed" line comes from the temporary `Config{...}` that was moved into the shared object.) **std::weak_ptr** observes a shared object without keeping it alive; use it to break **reference cycles** (A owns B and B owns A would never be freed).

## Choosing

| Situation | Use |
| --- | --- |
| Object fits as a member or local | A plain value (best) |
| Function needs to use an object owned elsewhere | `T&` / `const T&`, or `T*` if it may be absent |
| One owner, heap needed (polymorphism, large or optional object) | `std::unique_ptr<T>` |
| Genuinely shared ownership | `std::shared_ptr<T>` |
| Observe a shared object without owning | `std::weak_ptr<T>` |

Pass smart pointers to functions only when the function is about **ownership** (takes it: `unique_ptr<T>` by value; may share it: `shared_ptr<T>`); otherwise pass a reference to the object.

## Common mistakes

- **`new` and `delete` in application code.**
- **`shared_ptr` everywhere** by default.
- **Reference cycles** of `shared_ptr` (use `weak_ptr`).
- **Passing `const std::shared_ptr<T>&`** to functions that just use the object.

## Try it

Design ownership for a simple game: a `World` holds many `Entity` objects of different types (players, enemies); enemies need to know the current target player but must not keep it alive if the player leaves. Which pointer types do you use?

Possible answer: `World` owns entities in `std::vector<std::unique_ptr<Entity>>` (polymorphic, one owner); if players can be shared across systems, make players `std::shared_ptr<Player>` and give enemies a `std::weak_ptr<Player>` target that they `lock()` before use (or, simpler, store a player id and look it up in the world each frame).

## Summary

- Smart pointers are RAII owners of heap objects; ownership is visible in the type.
- `unique_ptr` (one owner, move-only, zero overhead) is the default; `shared_ptr` for genuinely shared ownership; `weak_ptr` to observe and break cycles.
- Prefer plain values and references; use `make_unique` and `make_shared` instead of `new`.

## Key terms

- **Smart pointer:** An object that owns and automatically deletes another object.
- **std::unique_ptr:** Exclusive ownership.
- **std::shared_ptr:** Shared ownership with reference counting.
- **std::weak_ptr:** A non-owning observer of a shared object.
- **Reference cycle:** Objects owning each other so they're never freed.
