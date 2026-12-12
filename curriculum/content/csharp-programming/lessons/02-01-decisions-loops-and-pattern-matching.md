---
title: Decisions, loops and pattern matching
module: 2
position: 1
minutes: 30
objectives:
  - Use if, switch statements and switch expressions
  - Write for, foreach, while and do loops
  - Apply pattern matching to simplify decisions
skills: [csharp-fundamentals]
sources:
  - title: "Microsoft Learn: Selection statements"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/selection-statements
  - title: "Microsoft Learn: Iteration statements"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/statements/iteration-statements
  - title: "Microsoft Learn: Pattern matching overview"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/functional/pattern-matching
---

## Why this matters

Every program makes decisions and repeats work. C# has the familiar `if` and loops, plus **pattern matching** and **switch expressions**, which make complex decisions short and safe: the compiler can even warn you when you forgot a case.

## if / else

```text
int score = 72;
if (score >= 90)
{
    Console.WriteLine("Excellent");
}
else if (score >= 60)
{
    Console.WriteLine("Pass");        // printed
}
else
{
    Console.WriteLine("Fail");
}
```

Conditions must be `bool`: `if (count)` is an error in C# (unlike Python), write `if (count > 0)`. Always use braces, even for one line.

## switch statements and switch expressions

```text
string day = "Sat";
switch (day)
{
    case "Sat":
    case "Sun":
        Console.WriteLine("Weekend");
        break;                           // required: no fall-through between cases with code
    default:
        Console.WriteLine("Weekday");
        break;
}
```

A **switch expression** returns a value and is usually clearer:

```text
string Grade(int score) => score switch
{
    >= 90 => "A",
    >= 80 => "B",
    >= 70 => "C",
    >= 60 => "D",
    < 0 or > 100 => throw new ArgumentOutOfRangeException(nameof(score)),
    _ => "F"                             // discard: everything else
};

Console.WriteLine(Grade(85));            // B
Console.WriteLine(Grade(42));            // F
```

## Pattern matching

Patterns test the **shape** of a value:

```text
object[] things = { 42, "hello", 3.5, null!, new int[] { 1, 2, 3 } };

foreach (var thing in things)
{
    string description = thing switch
    {
        int n when n > 40 => $"big int {n}",            // type pattern + guard
        int n => $"int {n}",
        string { Length: > 3 } s => $"long string '{s}'", // property pattern
        double d => $"double {d}",
        int[] { Length: 3 } arr => $"array of 3, first {arr[0]}",
        null => "null",
        _ => "something else"
    };
    Console.WriteLine(description);
}
```

Output:

```text
big int 42
long string 'hello'
double 3.5
null
array of 3, first 1
```

Other patterns: `is` checks (`if (obj is string text) { ... }`), relational (`< 0`), logical (`and`, `or`, `not`: `if (input is not null)`), and tuple patterns (`(isMember, total) switch { (true, > 100) => ..., ... }`).

## Loops

```text
for (int i = 1; i <= 3; i++)
    Console.Write(i + " ");              // 1 2 3

string[] fruits = { "apple", "banana", "cherry" };
foreach (string fruit in fruits)
    Console.Write(fruit.ToUpper() + " "); // APPLE BANANA CHERRY

int n = 37, steps = 0;
while (n != 1)                           // Collatz sequence
{
    n = n % 2 == 0 ? n / 2 : 3 * n + 1;
    steps++;
}
Console.WriteLine($"\nsteps: {steps}");  // steps: 21

string? input;
do
{
    Console.Write("Type 'quit' to exit: ");
    input = Console.ReadLine();
} while (input != "quit");
```

`break` leaves a loop; `continue` skips to the next iteration. Use `foreach` when you just need each item, `for` when you need the index.

## Common mistakes

- **Missing `break`** in switch statements (compile error) or using fall-through expectations from C.
- **Modifying a collection inside `foreach`** (throws InvalidOperationException).
- **Off-by-one errors**: `i <= array.Length` reads past the end.
- **Long if/else chains** that a switch expression would express more clearly.

## Try it

Write a switch expression that returns the shipping cost: free for a known method if the order total is 50 or more; 4.99 for "standard"; 9.99 for "express"; throw for anything else.

Possible answer:

```text
decimal Shipping(decimal total, string method) => method switch
{
    "standard" or "express" when total >= 50m => 0m,
    "standard" => 4.99m,
    "express" => 9.99m,
    _ => throw new ArgumentException($"Unknown method {method}")
};
```

## Summary

- `if` needs bool conditions; use braces.
- Switch statements need `break`; switch expressions return values and pair well with patterns.
- Patterns test types, properties, ranges and combinations; loops: for, foreach, while, do.

## Key terms

- **Switch expression:** A switch that produces a value.
- **Pattern matching:** Testing a value's type and shape.
- **Discard (_):** Matches anything.
- **Guard (when):** Extra condition on a pattern.
- **foreach:** Loop over each item of a collection.
