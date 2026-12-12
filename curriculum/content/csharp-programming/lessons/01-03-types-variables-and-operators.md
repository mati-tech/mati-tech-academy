---
title: Types, variables and operators
module: 1
position: 3
minutes: 30
objectives:
  - Declare variables with built-in types and var
  - Convert between types safely
  - Use arithmetic, comparison and logical operators
skills: [csharp-fundamentals]
sources:
  - title: "Microsoft Learn: Built-in types"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/built-in-types
  - title: "Microsoft Learn: Casting and type conversions"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/types/casting-and-type-conversions
  - title: "Microsoft Learn: Arithmetic operators"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/arithmetic-operators
---

## Why this matters

In Python a variable can hold anything. In C# every variable has a fixed type, chosen when you declare it. That catches mistakes early, but you need to know the types, how they convert and a few surprises (integer division, overflow, rounding) that differ from Python.

## Declaring variables

```text
int age = 36;
double height = 1.72;
string name = "Ada";
bool isStudent = false;
char grade = 'A';                 // single quotes for one character
var city = "London";              // type inferred: still string, still static
const double VatRate = 0.20;      // compile-time constant
```

`var` doesn't make a variable dynamic; the compiler infers the type from the value and it can't change later (`city = 5;` is an error). A variable must be assigned before it's read.

## Built-in types

| Type | Size | Range / notes |
| --- | --- | --- |
| `int` | 32-bit | about ±2.1 billion; the default for whole numbers |
| `long` | 64-bit | about ±9.2 × 10^18 (suffix `L`) |
| `byte`, `short` | 8, 16-bit | small integers |
| `double` | 64-bit | floating point, about 15–17 digits (default for decimals) |
| `float` | 32-bit | suffix `f`, less precise (graphics, games) |
| `decimal` | 128-bit | 28–29 exact decimal digits, suffix `m`: **use for money** |
| `bool` | | `true` / `false` |
| `char` | 16-bit | one UTF-16 character |
| `string` | | immutable text |

Underscores make big numbers readable: `int population = 8_100_000;`.

## Arithmetic surprises

```text
int a = 7, b = 2;
Console.WriteLine(a / b);           // 3     integer division drops the fraction
Console.WriteLine(a % b);           // 1     remainder
Console.WriteLine((double)a / b);   // 3.5   convert one side first

Console.WriteLine(0.1 + 0.2);       // 0.30000000000000004
Console.WriteLine(0.1m + 0.2m);     // 0.3   decimal is exact for decimal fractions

int max = int.MaxValue;
Console.WriteLine(max + 1);         // -2147483648   silent overflow (wraps around)
// checked(max + 1) throws OverflowException instead

Console.WriteLine(Math.Round(2.5)); // 2     "banker's rounding" to the even number
Console.WriteLine(Math.Round(2.5, MidpointRounding.AwayFromZero)); // 3
```

The comments show the output of each line.

## Conversions

- **Implicit** (safe, widening): `int` → `long` → `double` happens automatically.
- **Explicit cast** (may lose data): `(int)3.99` is `3` (truncates).
- **Parsing text:** `int.Parse("42")` throws on bad input; `int.TryParse(text, out int n)` returns `false` instead (lesson 2.3).
- **To text:** `n.ToString()`, interpolation `$"{n}"`, formats `$"{price:F2}"` (two decimals).

```text
long big = 42;                 // implicit
int truncated = (int)3.99;     // 3
double ratio = 1 / 3;          // 0 !  integer division happens before the assignment
double ratio2 = 1.0 / 3;       // 0.333...
```

## Operators

| Kind | Operators |
| --- | --- |
| Arithmetic | `+ - * / %`, `++ --` |
| Assignment | `= += -= *= /= ??=` |
| Comparison | `== != < > <= >=` |
| Logical | `&&` (and), `||` (or), `!` (not): short-circuit |
| Null | `??` (default if null), `?.` (call only if not null) |
| Conditional | `condition ? a : b` |

`==` on strings compares content (unlike Java). `&&` and `||` stop early: `user != null && user.IsActive` is safe.

## Common mistakes

- **Integer division** when a fraction was expected.
- **`double` for money**; use `decimal`.
- **Assuming `Math.Round(2.5)` is 3.**
- **Using `var` everywhere** so readers can't see types; use it when the type is obvious from the right-hand side.

## Try it

Write code that calculates the average of three exam marks (ints) correctly to one decimal place, and the total price of 3 items at 19.99 with 20% VAT using `decimal`.

Possible answer:

```text
int m1 = 70, m2 = 85, m3 = 90;
double average = (m1 + m2 + m3) / 3.0;
Console.WriteLine($"Average: {average:F1}");         // Average: 81.7

decimal price = 19.99m;
decimal total = price * 3 * 1.20m;
Console.WriteLine($"Total: {total:F2}");             // Total: 71.96
```

## Summary

- Every variable has a static type; `var` infers it; `const` for constants.
- Know int, long, double, decimal, bool, char and string; use decimal for money.
- Watch integer division, overflow and banker's rounding; convert explicitly and parse text carefully.

## Key terms

- **Static type:** A variable's type, fixed at compile time.
- **var:** Type inference for local variables.
- **Cast:** Explicit conversion such as (int)x.
- **decimal:** Exact base-10 numeric type for money.
- **Overflow:** Exceeding a type's range.
