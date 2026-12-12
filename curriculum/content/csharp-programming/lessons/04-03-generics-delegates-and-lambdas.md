---
title: Generics, delegates and lambdas
module: 4
position: 3
minutes: 30
objectives:
  - Write generic methods and classes with constraints
  - Use Func, Action and lambda expressions
  - Raise and handle events
skills: [csharp-oop-linq]
sources:
  - title: "Microsoft Learn: Generic type parameters"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/generics/
  - title: "Microsoft Learn: Lambda expressions"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/lambda-expressions
  - title: "Microsoft Learn: Events"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/events-overview
---

## Why this matters

`List<T>`, `Dictionary<TKey, TValue>` and LINQ exist because of generics and lambdas. Writing your own generic code avoids copy-pasting the same logic for each type, and passing behaviour as functions (delegates) makes code flexible: sorting rules, retry policies, event handlers.

## Generic methods and classes

```text
static T Largest<T>(IEnumerable<T> items) where T : IComparable<T>
{
    using var e = items.GetEnumerator();
    if (!e.MoveNext()) throw new InvalidOperationException("Empty sequence");
    T best = e.Current;
    while (e.MoveNext())
        if (e.Current.CompareTo(best) > 0) best = e.Current;
    return best;
}

Console.WriteLine(Largest(new[] { 3, 9, 4 }));              // 9
Console.WriteLine(Largest(new[] { "pear", "apple", "zebra" })); // zebra
```

`T` is a **type parameter**; the compiler creates type-safe versions for `int`, `string` and so on. The **constraint** `where T : IComparable<T>` allows calling `CompareTo`.

A generic class:

```text
public class Result<T>
{
    public bool Success { get; }
    public T? Value { get; }
    public string? Error { get; }
    private Result(bool ok, T? value, string? error) => (Success, Value, Error) = (ok, value, error);
    public static Result<T> Ok(T value) => new(true, value, null);
    public static Result<T> Fail(string error) => new(false, default, error);
}

Result<int> r = int.TryParse("12x", out var n) ? Result<int>.Ok(n) : Result<int>.Fail("not a number");
Console.WriteLine(r.Success ? r.Value.ToString() : r.Error);   // not a number
```

Constraints: `where T : class`, `struct`, `new()` (has a parameterless constructor), `notnull`, a base class or an interface.

## Delegates: functions as values

A **delegate** is a type for a method signature. Built-in ones cover most needs:

- `Func<T1, ..., TResult>`: takes arguments, returns a result (`Func<int, int, int>` for addition).
- `Action<T1, ...>`: takes arguments, returns nothing.
- `Predicate<T>`: returns bool (used by `List.RemoveAll`).

**Lambda expressions** create them inline: `x => x * 2`, `(a, b) => a + b`, `() => DateTime.Now`, or with a body `{ ... }`.

```text
Func<decimal, decimal> addVat = net => net * 1.2m;
Action<string> log = msg => Console.WriteLine($"[log] {msg}");

static T Retry<T>(Func<T> operation, int attempts, Action<string> onError)
{
    for (int i = 1; ; i++)
    {
        try { return operation(); }
        catch (Exception ex) when (i < attempts)
        {
            onError($"attempt {i} failed: {ex.Message}");
        }
    }
}

int calls = 0;
int value = Retry(() => ++calls < 3 ? throw new TimeoutException("slow") : 42, 5, log);
Console.WriteLine($"{value} after {calls} calls; {addVat(10m)}");
```

Output:

```text
[log] attempt 1 failed: slow
[log] attempt 2 failed: slow
42 after 3 calls; 12.0
```

Lambdas **capture** variables from the surrounding scope (closures), as `calls` is captured above. Methods can also be passed directly: `names.ForEach(Console.WriteLine)`.

## Events

**Events** let an object notify subscribers without knowing who they are (the observer pattern), as in UI buttons and timers.

```text
public class TemperatureSensor
{
    public event EventHandler<double>? TemperatureChanged;

    public void Report(double value)
    {
        TemperatureChanged?.Invoke(this, value);       // notify subscribers, if any
    }
}

var sensor = new TemperatureSensor();
sensor.TemperatureChanged += (_, t) => Console.WriteLine($"Display: {t} °C");
sensor.TemperatureChanged += (_, t) => { if (t > 30) Console.WriteLine("Alarm!"); };
sensor.Report(25);
sensor.Report(32);
```

Output:

```text
Display: 25 °C
Display: 32 °C
Alarm!
```

Subscribe with `+=`, unsubscribe with `-=` (forgetting to unsubscribe from long-lived publishers keeps subscribers in memory).

## Common mistakes

- **Using `object`** and casts where generics would keep type safety.
- **Over-generic code** nobody needs; start concrete.
- **Capturing loop variables or mutable state** unexpectedly in lambdas.
- **Raising events without the null check** (`?.Invoke`).

## Try it

Write a generic `static Dictionary<TKey, List<T>> GroupInto<T, TKey>(IEnumerable<T> items, Func<T, TKey> keySelector) where TKey : notnull` and use it to group words by length.

Possible answer: create `var result = new Dictionary<TKey, List<T>>();` loop over items, `var key = keySelector(item);` and `if (!result.TryGetValue(key, out var list)) result[key] = list = new List<T>(); list.Add(item);` then return result; call `GroupInto(words, w => w.Length)`.

## Summary

- Generics give type-safe reusable code; constraints say what a type parameter can do.
- Func, Action and Predicate delegates with lambdas pass behaviour as values; lambdas capture variables.
- Events implement publish/subscribe with += and -=.

## Key terms

- **Generic:** Code parameterised by type.
- **Constraint:** A requirement on a type parameter (where T : ...).
- **Delegate:** A type representing a method signature.
- **Lambda expression:** Inline anonymous function.
- **Event:** Notification mechanism for subscribers.
