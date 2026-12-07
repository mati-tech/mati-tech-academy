---
title: Structs and enums
module: 5
position: 1
minutes: 30
objectives:
  - Group related data into a struct and give it a name with typedef
  - Access members with the dot and arrow operators
  - Pass structs to functions by pointer, using const for read-only access
  - Name a fixed set of choices with enum
skills: [c-structs]
sources:
  - title: "cppreference.com: Struct declaration"
    url: https://en.cppreference.com/w/c/language/struct
  - title: "cppreference.com: Struct and union initialization"
    url: https://en.cppreference.com/w/c/language/struct_initialization
  - title: "cppreference.com: typedef declaration"
    url: https://en.cppreference.com/w/c/language/typedef
  - title: "cppreference.com: Enumerations"
    url: https://en.cppreference.com/w/c/language/enum
---

## Why this matters

A book has a title, an author, a year and a price. You could keep four separate arrays, `titles[]`, `authors[]`, `years[]` and `prices[]`, and hope the indexes always stay in step. Or you can group the four values into one unit. In Python you'd use a class or a dictionary; in C you use a **struct**. Structs are how C programs model real things, from a network packet to a game character.

## Defining a struct

```c
struct book {
    char title[64];
    char author[48];
    int year;
    double price;
};
```

This defines a new type, `struct book`, with four **members** (also called fields). It doesn't create any variables yet; it describes what a book looks like.

Create a variable and fill it in:

```c
#include <stdio.h>

struct book {
    char title[64];
    char author[48];
    int year;
    double price;
};

int main(void) {
    struct book b = {
        .title = "The C Programming Language",
        .author = "Kernighan and Ritchie",
        .year = 1988,
        .price = 2450.0,
    };

    printf("%s by %s (%d), %.2f rubles\n", b.title, b.author, b.year, b.price);
    b.price = b.price * 0.9;     /* 10% off */
    printf("Sale price: %.2f\n", b.price);
    return 0;
}
```

```text
The C Programming Language by Kernighan and Ritchie (1988), 2450.00 rubles
Sale price: 2205.00
```

- The `.title = …` form is a **designated initialiser**: it names each member, so the order doesn't matter and the code is easy to read. Members you leave out are set to zero.
- The **dot operator** reaches a member: `b.year`.

You can copy a whole struct with `=`, which copies every member, arrays included. You can't compare structs with `==`; compare the members you care about.

## typedef: shorter names

Writing `struct book` everywhere gets long. `typedef` creates an alias for a type:

```c
typedef struct {
    char title[64];
    int year;
    double price;
} Book;
```

Now `Book` is the type name, and you can write `Book b;`. This course uses typedef names with a capital letter, a common convention.

## Structs and functions

Passing a struct by value copies all of it, which is slow for big structs and means the function can't change the original. The usual style is to pass a **pointer**:

- `const Book *b` when the function only reads it;
- `Book *b` when the function changes it.

With a pointer, use the **arrow operator** `->` to reach a member. `b->price` is shorthand for `(*b).price`.

```c
#include <stdio.h>

typedef struct {
    char name[32];
    int quantity;
    double unit_price;
} Item;

double item_value(const Item *item) {
    return item->quantity * item->unit_price;
}

void restock(Item *item, int amount) {
    item->quantity += amount;
}

int main(void) {
    Item pens = {.name = "Gel pen", .quantity = 40, .unit_price = 35.0};
    printf("%s: %d in stock, worth %.2f\n", pens.name, pens.quantity, item_value(&pens));
    restock(&pens, 60);
    printf("%s: %d in stock, worth %.2f\n", pens.name, pens.quantity, item_value(&pens));
    return 0;
}
```

```text
Gel pen: 40 in stock, worth 1400.00
Gel pen: 100 in stock, worth 3500.00
```

`restock` changed the caller's `pens` because it received its address. `item_value` promises with `const` that it won't change anything.

## Arrays of structs

An array of structs is the C version of a table of records:

```c
#include <stdio.h>

typedef struct {
    char name[32];
    int quantity;
    double unit_price;
} Item;

int main(void) {
    Item stock[] = {
        {"Gel pen", 100, 35.0},
        {"Notebook A5", 12, 120.0},
        {"Stapler", 0, 450.0},
        {"Ruler 30 cm", 25, 60.0},
    };
    size_t n = sizeof stock / sizeof stock[0];
    double total = 0.0;

    printf("%-14s %5s %10s\n", "Item", "Qty", "Value");
    for (size_t i = 0; i < n; i++) {
        double value = stock[i].quantity * stock[i].unit_price;
        total += value;
        printf("%-14s %5d %10.2f%s\n", stock[i].name, stock[i].quantity, value,
               stock[i].quantity == 0 ? "  (out of stock)" : "");
    }
    printf("%-14s %5s %10.2f\n", "Total", "", total);
    return 0;
}
```

```text
Item             Qty      Value
Gel pen          100    3500.00
Notebook A5       12    1440.00
Stapler            0       0.00  (out of stock)
Ruler 30 cm       25    1500.00
Total                   6440.00
```

Here each struct is initialised by position (`{"Gel pen", 100, 35.0}`), in the order the members were declared. `stock[i].quantity` reads: element `i` of the array, then its `quantity` member.

## enum: named choices

When a value can only be one of a few options (a day of the week, an order status, a menu choice), an **enumeration** gives each option a name:

```c
#include <stdio.h>

typedef enum {
    STATUS_NEW,
    STATUS_PAID,
    STATUS_SHIPPED,
    STATUS_DELIVERED
} OrderStatus;

const char *status_text(OrderStatus s) {
    switch (s) {
    case STATUS_NEW:       return "waiting for payment";
    case STATUS_PAID:      return "being packed";
    case STATUS_SHIPPED:   return "on its way";
    case STATUS_DELIVERED: return "delivered";
    }
    return "unknown";
}

int main(void) {
    OrderStatus s = STATUS_PAID;
    printf("Order is %s\n", status_text(s));
    s = STATUS_SHIPPED;
    printf("Order is %s (code %d)\n", status_text(s), s);
    return 0;
}
```

```text
Order is being packed
Order is on its way (code 2)
```

- Enumeration constants are really integers, numbered from 0: `STATUS_NEW` is 0, `STATUS_PAID` is 1, and so on.
- Names make code readable: `if (s == STATUS_SHIPPED)` says much more than `if (s == 2)`.
- With `-Wall`, if a `switch` on an enum misses one of its values, GCC warns you, which catches forgotten cases when you add a new status later.

## Example: a struct with an enum inside

```c
#include <stdio.h>

typedef enum { FUEL_PETROL, FUEL_DIESEL, FUEL_ELECTRIC } Fuel;

typedef struct {
    char model[32];
    int year;
    Fuel fuel;
    double range_km;
} Car;

void print_car(const Car *c) {
    const char *fuel_names[] = {"petrol", "diesel", "electric"};
    printf("%-12s %d  %-8s  %5.0f km\n", c->model, c->year, fuel_names[c->fuel], c->range_km);
}

int main(void) {
    Car fleet[] = {
        {"City Hatch", 2023, FUEL_PETROL, 650},
        {"Family Van", 2021, FUEL_DIESEL, 900},
        {"Volt Mini", 2025, FUEL_ELECTRIC, 500},
    };
    for (size_t i = 0; i < sizeof fleet / sizeof fleet[0]; i++) {
        print_car(&fleet[i]);
    }
    return 0;
}
```

```text
City Hatch   2023  petrol      650 km
Family Van   2021  diesel      900 km
Volt Mini    2025  electric    500 km
```

Because enum values count from 0, they can index an array of names, as `fuel_names[c->fuel]` does. `&fleet[i]` passes the address of one element.

(The car models and figures are invented for this example.)

## Try it

1. Define a `typedef struct` for a `Student` with a name, a group code and three marks. Write `double student_average(const Student *s)`.
2. Create an array of four students and print the one with the highest average.
3. Add `typedef enum { TRAFFIC_RED, TRAFFIC_YELLOW, TRAFFIC_GREEN } Light;` and a function `Light next_light(Light l)` that returns the next light in the cycle red → green → yellow → red.

## Summary

- A `struct` groups related members of different types into one value; reach members with `.`.
- Designated initialisers (`.name = …`) make struct values clear; missing members become zero.
- `typedef` gives a type a shorter name, such as `Book`.
- Pass structs by pointer: `const T *` to read, `T *` to change; reach members through a pointer with `->`.
- Arrays of structs model tables of records.
- `enum` names a fixed set of integer choices and pairs well with `switch`.

## Key terms

- **struct:** A type that groups several named members into one value.
- **Member:** One named field inside a struct.
- **Designated initialiser:** An initialiser that names the member it sets, such as `.year = 1988`.
- **typedef:** A declaration that creates another name for an existing type.
- **Arrow operator:** `->`, which reaches a member through a pointer to a struct.
- **enum:** A type whose values are a set of named integer constants.
