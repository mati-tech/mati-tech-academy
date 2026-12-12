---
title: Exceptions and debugging
module: 5
position: 1
minutes: 30
objectives:
  - Throw, catch and filter exceptions
  - Clean up with using and finally
  - Debug with breakpoints and the debugger
skills: [dotnet-application-development, debugging]
sources:
  - title: "Microsoft Learn: Exceptions and exception handling"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/exceptions/
  - title: "Microsoft Learn: Best practices for exceptions"
    url: https://learn.microsoft.com/en-us/dotnet/standard/exceptions/best-practices-for-exceptions
  - title: "Visual Studio Code: Debugging C#"
    url: https://code.visualstudio.com/docs/csharp/debugging
---

## Why this matters

Files go missing, networks fail and users type nonsense. Exceptions are how .NET reports these problems. Handling them well keeps programs running and failures understandable; a debugger lets you see exactly what your code is doing instead of guessing with print statements.

## Throwing and catching

```text
try
{
    string text = File.ReadAllText("settings.json");
    var settings = JsonSerializer.Deserialize<Settings>(text)
        ?? throw new InvalidDataException("settings.json is empty");
}
catch (FileNotFoundException ex)
{
    Console.WriteLine($"Missing file: {ex.FileName}. Using defaults.");
}
catch (JsonException ex)
{
    Console.WriteLine($"settings.json is not valid JSON: {ex.Message}");
    throw;                         // rethrow, keeping the original stack trace
}
finally
{
    Console.WriteLine("Done loading settings");   // runs whatever happened
}
```

- Catch blocks are checked **top to bottom**; put specific types before general ones.
- `throw;` rethrows the same exception with its stack trace (`throw ex;` would reset it).
- **Exception filters**: `catch (HttpRequestException ex) when (ex.StatusCode == HttpStatusCode.NotFound)`.
- Wrap with context: `throw new OrderImportException($"Line {lineNo} is invalid", ex);` (the original becomes `InnerException`).

Common types: `ArgumentException` / `ArgumentNullException` / `ArgumentOutOfRangeException` (bad arguments), `InvalidOperationException` (wrong state), `FormatException`, `KeyNotFoundException`, `IOException`, `NullReferenceException` (a bug: fix it, don't catch it).

## Custom exceptions

```text
public class InsufficientFundsException(decimal requested, decimal available)
    : Exception($"Requested {requested}, but only {available} is available")
{
    public decimal Requested { get; } = requested;
    public decimal Available { get; } = available;
}
```

Create them when callers need to react to a specific situation. For **expected** outcomes (invalid user input, not found), prefer return values (`TryXxx`, `Result<T>`) to exceptions; exceptions are for exceptional situations and are relatively slow.

## Cleaning up: using

Objects holding resources (files, network connections, database connections) implement `IDisposable`. `using` disposes them automatically, even when exceptions happen:

```text
using var writer = new StreamWriter("log.txt", append: true);
writer.WriteLine($"{DateTime.UtcNow:O} started");
// writer.Dispose() is called at the end of the scope
```

## Where to catch

- **At boundaries** where you can do something: a UI shows a message, an API returns a 500 with a log entry, a background job retries.
- **Not everywhere**: `catch (Exception) { }` hides bugs. Global handlers (ASP.NET Core exception middleware, `AppDomain.UnhandledException`) log what slips through.
- **Log the whole exception** (`logger.LogError(ex, "...")`), including inner exceptions and stack trace.

## Debugging

In VS Code (C# Dev Kit), Visual Studio or Rider:

1. Click left of a line number to set a **breakpoint**; press **F5** to start debugging.
2. When execution stops, inspect **variables**, hover over expressions, add **watches**.
3. Step: **F10** step over, **F11** step into, **Shift+F11** step out, **F5** continue.
4. **Conditional breakpoints** (stop only when `orderId == 42`) and **logpoints** (print without changing code).
5. Look at the **call stack** to see how you got there; break on thrown exceptions to stop where the problem starts.

Read stack traces from the top: the first line in *your* code is usually where to look. `Debug.Assert(condition)` checks assumptions in debug builds.

## Common mistakes

- **Empty catch blocks.**
- **`throw ex;`** losing the stack trace.
- **Exceptions for normal control flow** (parsing input with try/catch instead of TryParse).
- **Catching `NullReferenceException`** instead of fixing the null.
- **Debugging with `Console.WriteLine` only.**

## Try it

A method `decimal Withdraw(decimal amount)` must reject non-positive amounts and amounts above the balance. Which exception types do you use, and how should a console menu handle them?

Possible answer: `ArgumentOutOfRangeException` for non-positive amounts (a caller bug or invalid input) and a custom `InsufficientFundsException` with Requested/Available properties for an expected business rule (or return a result instead). The menu validates input with TryParse first, then calls Withdraw in a try block, catching InsufficientFundsException to show "Only X available" and letting unexpected exceptions reach a top-level handler that logs them.

## Summary

- Throw specific exceptions; catch specific types where you can act; rethrow with `throw;`; use filters and inner exceptions.
- Use `using` for disposable resources and `finally` for cleanup; prefer TryXxx for expected failures.
- Debug with breakpoints, stepping, watches, conditional breakpoints and the call stack.

## Key terms

- **Exception:** An object representing an error, thrown and caught.
- **Exception filter:** A when clause on a catch.
- **InnerException:** The original exception wrapped by another.
- **IDisposable / using:** Pattern for releasing resources.
- **Breakpoint:** A place where the debugger pauses execution.
