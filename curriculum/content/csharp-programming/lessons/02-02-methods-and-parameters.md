---
title: Methods and parameters
module: 2
position: 2
minutes: 30
objectives:
  - Write methods with parameters and return values
  - Use optional, named, ref, out and params parameters
  - Overload methods and keep them small
skills: [csharp-fundamentals]
sources:
  - title: "Microsoft Learn: Methods"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/methods
  - title: "Microsoft Learn: Method parameters"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/method-parameters
  - title: "Microsoft Learn: C# identifier naming rules and conventions"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/identifier-names
---

## Why this matters

Methods (C#'s name for functions) break programs into named, reusable, testable pieces. C# adds features Python handles differently: declared parameter and return types, overloading, and ways to return several values. Good methods are the basis of readable code.

## Declaring methods

```text
static double CircleArea(double radius)
{
    return Math.PI * radius * radius;
}

static int Square(int x) => x * x;          // expression-bodied method

static void PrintLine(string text)           // void: returns nothing
{
    Console.WriteLine(text);
}
```

Parts: modifiers (`static`, `public`...), **return type**, **name** in PascalCase, **parameters** with types. In a top-level program you can write local functions without `static`. The compiler checks that every path returns a value of the right type.

## Parameter features

```text
// Optional parameters with defaults, named arguments
static string Greet(string name, string greeting = "Hello", bool shout = false)
{
    string text = $"{greeting}, {name}!";
    return shout ? text.ToUpper() : text;
}
Console.WriteLine(Greet("Ada"));                     // Hello, Ada!
Console.WriteLine(Greet("Bob", shout: true));        // HELLO, BOB!

// params: any number of arguments
static int Sum(params int[] numbers) => numbers.Sum();
Console.WriteLine(Sum(1, 2, 3, 4));                  // 10

// out: return extra values (the TryParse pattern)
static bool TryDivide(int a, int b, out int result)
{
    if (b == 0) { result = 0; return false; }
    result = a / b;
    return true;
}
if (TryDivide(10, 3, out int q)) Console.WriteLine(q); // 3

// Tuples: return several values cleanly
static (int Min, int Max) Range(int[] values) => (values.Min(), values.Max());
var (min, max) = Range(new[] { 4, 9, 1 });
Console.WriteLine($"{min}..{max}");                  // 1..9

// ref: the method can change the caller's variable
static void Double(ref int value) => value *= 2;
int n = 5;
Double(ref n);
Console.WriteLine(n);                                // 10
```

Prefer **return values and tuples** over `ref`/`out` in your own designs; `out` is mainly for the `TryXxx` pattern.

## Value and reference arguments

Arguments are passed **by value** by default: the method gets a copy. For value types (`int`, `double`, `struct`) the caller's variable can't change. For reference types (classes, arrays, lists) the copy is a reference to the **same object**, so the method can modify the object's contents (lesson 3.1).

```text
static void AddItem(List<string> list) => list.Add("new");
var items = new List<string>();
AddItem(items);
Console.WriteLine(items.Count);                      // 1
```

## Overloading

Several methods can share a name if their parameter lists differ:

```text
static double Area(double radius) => Math.PI * radius * radius;
static double Area(double width, double height) => width * height;
```

## Writing good methods

- **One job**, a descriptive verb name (`CalculateTax`, `LoadOrders`).
- **Short**: if it needs scrolling, split it.
- **Few parameters** (more than 3–4 suggests an object).
- **Validate arguments** early: `ArgumentNullException.ThrowIfNull(order);`, `ArgumentOutOfRangeException.ThrowIfNegative(qty);`.
- **XML doc comments** (`/// <summary>`) on public methods for IntelliSense.
- Recursion works like in Python; prefer loops for deep repetition (stack limits).

## Common mistakes

- **Not all code paths return a value** (compile error).
- **Using `out`/`ref` everywhere** instead of returning results.
- **Boolean flag parameters** that make calls unreadable (`Save(true, false)`); use named arguments or separate methods.
- **Methods doing input, calculation and output together**, which can't be tested.

## Try it

Write `static (decimal Net, decimal Vat) SplitGross(decimal gross, decimal rate = 0.20m)` that splits a gross price into net and VAT, rounded to 2 decimals, and call it for 120.

Possible answer:

```text
static (decimal Net, decimal Vat) SplitGross(decimal gross, decimal rate = 0.20m)
{
    decimal net = Math.Round(gross / (1 + rate), 2);
    return (net, gross - net);
}
var (net, vat) = SplitGross(120m);
Console.WriteLine($"{net:F2} + {vat:F2}");     // 100.00 + 20.00
```

## Summary

- Methods declare a return type, a name and typed parameters; expression bodies shorten simple ones.
- Optional, named, params, out, ref and tuples cover different calling needs; prefer returns and tuples.
- Arguments are copies (of values or references); overload by parameter lists; keep methods small and focused.

## Key terms

- **Method:** A named block of code with parameters and a return type.
- **void:** Return type meaning "returns nothing".
- **Overloading:** Same method name with different parameters.
- **out parameter:** Extra value returned through a parameter.
- **Tuple:** A lightweight group of values such as (int Min, int Max).
