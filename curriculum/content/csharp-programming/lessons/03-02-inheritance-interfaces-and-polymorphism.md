---
title: Inheritance, interfaces and polymorphism
module: 3
position: 2
minutes: 30
objectives:
  - Derive classes and override virtual members
  - Define and implement interfaces
  - Prefer composition and program to interfaces
skills: [csharp-oop-linq]
sources:
  - title: "Microsoft Learn: Inheritance"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/object-oriented/inheritance
  - title: "Microsoft Learn: Interfaces"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/interfaces
  - title: "Microsoft Learn: Polymorphism"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/object-oriented/polymorphism
---

## Why this matters

Real systems have families of related things: payment methods, shapes, notifications, file stores. Inheritance and interfaces let code work with "any payment method" without knowing which one, so you can add new kinds without changing existing code. Interfaces are also how .NET does dependency injection and testing.

## Inheritance

A class can derive from **one** base class, inheriting its members. The base marks members `virtual` (or `abstract`) and subclasses `override` them.

```text
public abstract class Shape                    // abstract: can't be created directly
{
    public string Name { get; }
    protected Shape(string name) => Name = name;

    public abstract double Area();              // every shape must implement
    public virtual string Describe() => $"{Name} with area {Area():F2}";
}

public class Circle(double radius) : Shape("Circle")
{
    public double Radius { get; } = radius;
    public override double Area() => Math.PI * Radius * Radius;
}

public class Rectangle(double width, double height) : Shape("Rectangle")
{
    public override double Area() => width * height;
    public override string Describe() => base.Describe() + $" ({width} x {height})";
}
```

**Polymorphism**: code that uses the base type calls the right override at run time.

```text
List<Shape> shapes = [new Circle(1), new Rectangle(2, 3)];
foreach (Shape s in shapes)
    Console.WriteLine(s.Describe());
```

Output:

```text
Circle with area 3.14
Rectangle with area 6.00 (2 x 3)
```

All classes ultimately derive from `object` (with `ToString`, `Equals`, `GetHashCode`). `sealed` prevents further inheritance.

## Interfaces

An **interface** is a contract: a set of members a type promises to provide. A class can implement **many** interfaces.

```text
public interface INotifier
{
    Task SendAsync(string to, string message);
}

public class EmailNotifier : INotifier
{
    public Task SendAsync(string to, string message)
    {
        Console.WriteLine($"Email to {to}: {message}");
        return Task.CompletedTask;
    }
}

public class SmsNotifier : INotifier
{
    public Task SendAsync(string to, string message)
    {
        Console.WriteLine($"SMS to {to}: {message}");
        return Task.CompletedTask;
    }
}

public class OrderService(INotifier notifier)          // depends on the contract, not a class
{
    public async Task PlaceOrderAsync(string customer)
    {
        // ... save the order ...
        await notifier.SendAsync(customer, "Your order is confirmed");
    }
}

await new OrderService(new SmsNotifier()).PlaceOrderAsync("+44 7700 900123");
```

Output:

```text
SMS to +44 7700 900123: Your order is confirmed
```

`OrderService` works with any notifier, including a fake one in tests (lesson 5.3). .NET is full of interfaces: `IEnumerable<T>`, `IDisposable`, `IComparable<T>`, `ILogger<T>`.

## Abstract class or interface?

| Abstract class | Interface |
| --- | --- |
| "Is a" relationship with shared code and state | "Can do" capability |
| One base class only | Many interfaces per class |
| Constructors, fields, protected members | Members (and default implementations), no instance fields |

## Composition over inheritance

Deep hierarchies (`Animal → Bird → FlyingBird → Parrot`) become rigid. Prefer building objects from collaborators passed in through constructors (**composition**), as `OrderService` does with `INotifier`. Use inheritance for genuine "is a" families with shared behaviour.

The **SOLID** principles summarise good OO design; two matter immediately: classes should be **open for extension but closed for modification** (add a new `INotifier` without editing `OrderService`), and should **depend on abstractions**, not concrete classes.

## Common mistakes

- **Forgetting `virtual`/`override`** (using `new` hides members, which breaks polymorphism).
- **Inheritance just to reuse a method** (use composition).
- **Huge interfaces** forcing classes to implement things they don't need; keep them small.
- **Type checks everywhere** (`if (shape is Circle) ... else if ...`) instead of polymorphic methods.

## Try it

Design a discount system: an interface `IDiscount` with `decimal Apply(decimal total)`, implementations `PercentageDiscount(decimal percent)` and `FixedDiscount(decimal amount)` (never below zero), and a `Checkout` class that applies a list of discounts in order.

Possible answer: `public interface IDiscount { decimal Apply(decimal total); }`; `public class PercentageDiscount(decimal percent) : IDiscount { public decimal Apply(decimal total) => total * (1 - percent / 100); }`; `public class FixedDiscount(decimal amount) : IDiscount { public decimal Apply(decimal total) => Math.Max(0, total - amount); }`; `public class Checkout(IEnumerable<IDiscount> discounts) { public decimal Total(decimal subtotal) => discounts.Aggregate(subtotal, (t, d) => d.Apply(t)); }`.

## Summary

- Classes inherit from one base; virtual/abstract members are overridden for polymorphism.
- Interfaces are contracts; classes implement many; code against interfaces for flexibility and testing.
- Prefer composition and small interfaces; avoid type-checking chains.

## Key terms

- **Inheritance:** Deriving a class from a base class.
- **virtual / override:** Allow / provide a replacement implementation.
- **abstract:** Must be implemented by subclasses; can't be instantiated.
- **Interface:** A contract of members.
- **Polymorphism:** Calling the right implementation through a base type.
