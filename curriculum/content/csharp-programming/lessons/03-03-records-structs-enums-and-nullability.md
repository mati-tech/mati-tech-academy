---
title: Records, structs, enums and nullability
module: 3
position: 3
minutes: 30
objectives:
  - Use records for immutable data
  - Choose between classes, structs and records
  - Use enums and nullable reference types to prevent bugs
skills: [csharp-oop-linq]
sources:
  - title: "Microsoft Learn: Records"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/records
  - title: "Microsoft Learn: Nullable reference types"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references
  - title: "Microsoft Learn: Choosing between class and struct"
    url: https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/choosing-between-class-and-struct
---

## Why this matters

Not every type needs to be a full class with behaviour. Data transfer objects, API responses, coordinates and settings are mostly *data*. C# gives you records for that, structs for small values, enums for fixed sets of options, and nullable reference types to stop the most common runtime crash in .NET: `NullReferenceException`.

## Records

A **record** is a type designed for data: concise syntax, **value-based equality**, a readable `ToString`, and easy non-destructive copies with `with`.

```text
public record Address(string Street, string City, string Country);
public record Customer(string Name, string Email, Address Address);

var a1 = new Address("1 Main St", "Leeds", "UK");
var a2 = new Address("1 Main St", "Leeds", "UK");
Console.WriteLine(a1 == a2);              // True   (same data, unlike classes)
Console.WriteLine(a1);                    // Address { Street = 1 Main St, City = Leeds, Country = UK }

var moved = a1 with { City = "York" };    // copy with one change; a1 is unchanged
Console.WriteLine(moved.City);            // York
var (street, city, _) = moved;            // deconstruction
```

Positional record properties are init-only, so records are immutable by default, which makes them safe to share. `record struct` gives a value-type record.

## Structs

A **struct** is a **value type**: the variable holds the data itself, and assignment copies it.

```text
public readonly record struct Point(double X, double Y)
{
    public double DistanceTo(Point other) => Math.Sqrt(Math.Pow(X - other.X, 2) + Math.Pow(Y - other.Y, 2));
}

var p = new Point(0, 0);
var q = p with { X = 3 };
Console.WriteLine(p.DistanceTo(q with { Y = 4 }));   // 5
```

Use structs for **small** (roughly up to 16 bytes), immutable values used in large numbers (points, colours, money amounts), where avoiding heap allocations helps performance. Otherwise use classes or records.

| Use | When |
| --- | --- |
| **class** | Entities with identity and behaviour (BankAccount, OrderService) |
| **record** | Immutable data compared by value (DTOs, events, results) |
| **struct / record struct** | Small, short-lived values in big numbers |

## Enums

An **enum** names a fixed set of options instead of magic strings or numbers:

```text
public enum OrderStatus { Pending, Paid, Shipped, Cancelled }

OrderStatus status = OrderStatus.Paid;
string message = status switch
{
    OrderStatus.Pending => "Waiting for payment",
    OrderStatus.Paid => "Preparing your order",
    OrderStatus.Shipped => "On its way",
    OrderStatus.Cancelled => "Cancelled",
    _ => throw new ArgumentOutOfRangeException(nameof(status))
};
Console.WriteLine(message);                       // Preparing your order
Console.WriteLine(status.ToString());             // Paid
Console.WriteLine(Enum.TryParse<OrderStatus>("Shipped", out var s) ? s.ToString() : "invalid");  // Shipped
```

Enums are integers underneath (Pending = 0...). `[Flags]` enums combine values (`Read | Write`).

## Nullable reference types

With `<Nullable>enable</Nullable>` (the default in new projects), the compiler tracks which references may be null:

- `string name` must never be null; `string? nickname` may be.
- Using a maybe-null value without checking gives a **warning**.

```text
string? FindEmail(string user) => user == "ada" ? "ada@example.com" : null;

string? email = FindEmail("bob");
// Console.WriteLine(email.Length);          // warning CS8602: possible null dereference
Console.WriteLine(email?.Length ?? 0);       // 0      (?. returns null, ?? supplies a default)
if (email is not null)
    Console.WriteLine(email.Length);         // safe: compiler knows it's not null here
```

Tools: `?.`, `??`, `??=`, `is null` / `is not null`, `ArgumentNullException.ThrowIfNull(x)`, and the null-forgiving `!` (only when you're certain; it silences the compiler). Treat nullable warnings as errors in serious projects (`<WarningsAsErrors>nullable</WarningsAsErrors>`).

## Common mistakes

- **Mutable classes for simple data** that should be records.
- **Large or mutable structs**, causing confusing copies.
- **Magic strings** ("paid", "PAID", "Payed") instead of enums.
- **Sprinkling `!`** to silence nullable warnings instead of handling null.

## Try it

Model a parcel tracking event as an immutable type with a tracking number, a status enum (`Created`, `InTransit`, `Delivered`, `Returned`), a timestamp and an optional note, then create an updated copy with a new status.

Possible answer: `public enum ParcelStatus { Created, InTransit, Delivered, Returned }` and `public record ParcelEvent(string TrackingNumber, ParcelStatus Status, DateTimeOffset At, string? Note = null);` then `var e2 = e1 with { Status = ParcelStatus.Delivered, At = DateTimeOffset.UtcNow };`.

## Summary

- Records: concise, immutable data with value equality and `with` copies.
- Structs are value types for small values; classes for entities with identity and behaviour.
- Enums replace magic values; nullable reference types make null handling explicit.

## Key terms

- **Record:** A data type with value-based equality.
- **with expression:** Creates a modified copy.
- **Value type:** Type whose variables hold the data itself.
- **Enum:** A named set of constant values.
- **Nullable reference type:** A reference marked with ? that may be null.
