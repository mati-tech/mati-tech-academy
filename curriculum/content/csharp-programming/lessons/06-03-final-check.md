---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Read and explain C# programs
  - Show the course outcomes in a final quiz
skills: [csharp-fundamentals, csharp-oop-linq, dotnet-application-development]
sources:
  - title: "Microsoft Learn: C# documentation"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/
  - title: "Microsoft Learn: .NET application architecture guides"
    url: https://dotnet.microsoft.com/en-us/learn/dotnet/architecture-guides
---

## You've reached the end

You can now write modern C# and build .NET applications: use the CLI and project files, types, control flow and pattern matching, methods, strings and safe input; design with classes, interfaces, records, structs, enums and nullable types; process data with collections, LINQ, generics and lambdas; handle exceptions, files, JSON and async code; test with xUnit; and build a web API with ASP.NET Core and EF Core. The final quiz checks the ideas; the capstone asks you to build a complete application.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Getting started | Explain .NET; create, build and run projects; use types correctly (decimal for money, integer division) |
| 2. Control flow and methods | Use switch expressions and patterns; write methods with tuples and out; parse input with TryParse and format by culture |
| 3. Object-oriented C# | Design encapsulated classes; use interfaces and polymorphism; choose records, structs and enums; handle nulls |
| 4. Collections, LINQ, generics | Choose collections; query with LINQ; write generic code, lambdas and events |
| 5. Real programs | Handle exceptions and debug; use files, JSON and async/await; unit test with xUnit |
| 6. Applications | Build minimal APIs with DI and configuration; persist data with EF Core and migrations |

## Read this code

What does it print, and what would you improve?

```text
var prices = new List<decimal> { 19.99m, 5m, 42.50m };
var cheap = prices.Where(p => p < 20m);
prices.Add(1m);
Console.WriteLine(cheap.Count());
Console.WriteLine(prices.Sum() / prices.Count);
```

Answer: it prints `3` (deferred execution: 19.99, 5 and the newly added 1 are counted when `Count()` runs) and then `17.1225` (68.49 / 4). Improvements: call `ToList()` if a snapshot was intended, use `prices.Average()`, and format the result (`:F2`) for display.

## Where to go next

- **Certifications and paths:** Microsoft Learn paths for ASP.NET Core and Azure (AZ-204 Azure Developer).
- **Courses here:** Web APIs (compare with FastAPI), Databases, Containers with Docker, CI/CD Pipelines, System Design.
- **Specialise:** Unity game development, desktop apps with Avalonia or WPF, cloud services on Azure, Blazor for web UIs in C#.
- **Practice:** Exercism's C# track, contribute to open-source .NET projects, build your capstone further.

## Key terms

- **.NET SDK:** Tools to build and run C# programs.
- **Record:** Immutable data type with value equality.
- **LINQ:** Query syntax over collections and databases.
- **async / await:** Non-blocking asynchronous code.
- **Dependency injection:** Providing services through constructors or parameters.
