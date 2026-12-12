---
title: Classes, objects and properties
module: 3
position: 1
minutes: 30
objectives:
  - Define classes with fields, properties and constructors
  - Use encapsulation and access modifiers
  - Understand reference and value semantics
skills: [csharp-oop-linq]
sources:
  - title: "Microsoft Learn: Classes"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/classes
  - title: "Microsoft Learn: Properties"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/classes-and-structs/properties
  - title: "Microsoft Learn: Access modifiers"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/classes-and-structs/access-modifiers
---

## Why this matters

C# is built around types you define yourself. A class bundles data with the operations allowed on it and protects that data from invalid changes. Almost all .NET code, from ASP.NET controllers to Unity game objects, is classes, so designing them well is central to the language.

## A class

```text
public class BankAccount
{
    private decimal _balance;                       // field: private state

    public string Owner { get; }                    // read-only property
    public string Number { get; }
    public decimal Balance => _balance;             // computed, read-only from outside
    public DateTime OpenedAt { get; } = DateTime.UtcNow;
    public string? Nickname { get; set; }           // read-write auto-property

    public BankAccount(string owner, string number, decimal initialDeposit = 0)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(owner);
        Owner = owner;
        Number = number;
        if (initialDeposit > 0) Deposit(initialDeposit);
    }

    public void Deposit(decimal amount)
    {
        if (amount <= 0) throw new ArgumentOutOfRangeException(nameof(amount), "Deposit must be positive");
        _balance += amount;
    }

    public bool TryWithdraw(decimal amount)
    {
        if (amount <= 0 || amount > _balance) return false;
        _balance -= amount;
        return true;
    }

    public override string ToString() => $"{Number} ({Owner}): {_balance:F2}";
}
```

Put each class in its own file (`BankAccount.cs`) in real projects. In a single `Program.cs` with top-level statements, type declarations must come *after* the statements; lessons in this course show types first for readability.

Using it:

```text
var account = new BankAccount("Ada", "GB-001", 100m);
account.Deposit(50m);
bool ok = account.TryWithdraw(500m);
Console.WriteLine(ok);              // False
Console.WriteLine(account);         // GB-001 (Ada): 150.00
// account.Balance = 1_000_000;    // compile error: no setter
```

## Members

- **Fields** hold data; keep them `private` (convention `_camelCase`).
- **Properties** expose data with control: `{ get; set; }`, `{ get; }` (set only in the constructor), `{ get; private set; }`, `{ get; init; }` (set only during creation), computed `=> expression`, or full bodies with validation.
- **Constructors** initialise objects; **primary constructors** shorten simple ones: `public class Point(int x, int y) { public int X => x; }`.
- **Methods** are operations; **static** members belong to the type, not an instance (`Math.Max`, a counter of all accounts).

**Object initialisers** set properties at creation: `var p = new Product { Name = "Pen", Price = 1.5m };`.

## Access modifiers

| Modifier | Visible to |
| --- | --- |
| `public` | everyone |
| `private` | this class only (default for members) |
| `protected` | this class and subclasses |
| `internal` | this project/assembly (default for classes) |

**Encapsulation**: expose the smallest public surface that's useful, keep invariants (a balance can't be negative) inside the class, and offer operations (`Deposit`) instead of raw setters.

## Reference semantics

Classes are **reference types**: variables hold a reference to an object on the heap. Copying the variable copies the reference.

```text
var a = new BankAccount("Ada", "A1", 10m);
var b = a;                 // same object
b.Deposit(5m);
Console.WriteLine(a.Balance);   // 15
Console.WriteLine(a == b);      // True  (same reference)
var c = new BankAccount("Ada", "A1", 15m);
Console.WriteLine(a == c);      // False (different objects, even with equal data)
```

Value types (`int`, `struct`, lesson 3.3) are copied entirely. `null` means "no object"; calling a method on null throws `NullReferenceException` (nullable reference types help prevent it, lesson 3.3).

## Common mistakes

- **Public fields** that anyone can set to invalid values.
- **Setters for everything** ("anemic" classes with no behaviour).
- **Huge "god classes"** that do everything.
- **Expecting `==` to compare object contents** for classes (use records, lesson 3.3, or implement equality).

## Try it

Design a `Thermostat` class with a target temperature between 5 and 30 °C, a `CurrentTemperature` property, methods `Increase()` and `Decrease()` in 0.5° steps (never leaving the range), and a computed `IsHeating` (current < target).

Possible answer: a private `_target` field with a public `Target` property whose getter returns it; a constructor that validates the initial target; `Increase()` sets `_target = Math.Min(30, _target + 0.5)`, `Decrease()` uses `Math.Max(5, _target - 0.5)`; `public double CurrentTemperature { get; set; }`; `public bool IsHeating => CurrentTemperature < _target;`.

## Summary

- Classes combine private state with public properties, constructors and methods.
- Use properties (get/set/init/computed) and access modifiers to protect invariants.
- Classes are reference types: variables share objects; `==` compares references by default.

## Key terms

- **Class:** A reference type defining data and behaviour.
- **Property:** A member with get/set accessors.
- **Constructor:** Initialises a new object.
- **Encapsulation:** Hiding internal state behind a controlled interface.
- **Reference type:** A type whose variables hold references to objects.
