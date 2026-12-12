---
title: Why C# and .NET
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe what C# and .NET are used for
  - Explain how C# code is compiled and run
  - Compare C# with Python
skills: [csharp-fundamentals]
sources:
  - title: "Microsoft Learn: A tour of the C# language"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/tour-of-csharp/
  - title: "Microsoft Learn: Introduction to .NET"
    url: https://learn.microsoft.com/en-us/dotnet/core/introduction
  - title: ".NET support policy"
    url: https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core
---

## Why this matters

C# is one of the most widely used languages in business software, web back ends, cloud services, desktop apps and games (Unity). It's fast, strongly typed, has excellent tools and runs on Windows, Linux and macOS. If you already know Python, C# shows you how a statically typed, compiled language helps on large projects, and opens many job opportunities.

## What C# and .NET are

- **C#** (pronounced "C sharp") is the language: object-oriented, with functional features, created at Microsoft in 2000 and updated yearly (C# 14 arrived with .NET 10 in November 2025).
- **.NET** is the free, open-source platform: the **runtime** (CLR) that executes programs, the huge **base class library** (collections, files, networking, JSON, cryptography) and the **SDK** with the `dotnet` command-line tool.
- **Even-numbered .NET versions are LTS** (long-term support, 3 years); odd versions get shorter support. Use the current LTS for new projects.

## Where it's used

| Area | Technology |
| --- | --- |
| Web APIs and websites | ASP.NET Core (one of the fastest web frameworks) |
| Cloud and microservices | Azure Functions, containers, gRPC |
| Desktop apps | WPF, WinForms, WinUI, Avalonia, .NET MAUI |
| Mobile | .NET MAUI |
| Games | Unity, Godot (C# support) |
| Enterprise systems | Banking, logistics, healthcare back ends |

## From code to running program

1. You write `.cs` files.
2. The **C# compiler** (Roslyn) turns them into **IL** (intermediate language) inside a `.dll` assembly, checking types first: many mistakes are caught before running.
3. At run time the **CLR** uses a **JIT** (just-in-time) compiler to turn IL into fast machine code for your CPU; the **garbage collector** frees memory automatically.
4. Optionally, **Native AOT** compiles ahead of time into a single native executable with fast start-up.

## C# compared with Python

| | Python | C# |
| --- | --- | --- |
| Typing | Dynamic: types checked at run time | Static: types checked at compile time |
| Execution | Interpreted (bytecode) | Compiled to IL, JIT to machine code |
| Speed | Slower for CPU-heavy work | Usually much faster |
| Blocks | Indentation | Braces `{ }` and semicolons |
| Naming | `snake_case` | `PascalCase` methods/types, `camelCase` locals |
| Tooling | Many editors | Rich IDE support: refactoring, debugging, IntelliSense |

```text
# Python
def greet(name):
    return f"Hello, {name}!"
print(greet("Ada"))

// C#
string Greet(string name) => $"Hello, {name}!";
Console.WriteLine(Greet("Ada"));
```

Both print `Hello, Ada!`. In C#, the compiler knows `name` is a string, so calling `Greet(42)` is an error before the program even runs.

## Common mistakes

- **Thinking C# is Windows-only**: modern .NET runs everywhere.
- **Confusing .NET Framework (old, Windows-only, 4.8) with modern .NET** (5, 6, 7, 8, 9, 10...). New projects use modern .NET.
- **Fighting the type system** instead of using it to catch bugs early.

## Try it

1. List three kinds of applications you could build with C# and the technology for each.
2. What does the compiler produce from your `.cs` files, and what turns it into machine code?

Possible answers: 1. A web API with ASP.NET Core, a game with Unity, a desktop app with WPF or Avalonia (or a mobile app with .NET MAUI). 2. IL code in a .dll assembly; the CLR's JIT compiler turns it into machine code at run time (or Native AOT ahead of time).

## Summary

- C# is a modern, statically typed language; .NET is the cross-platform runtime, libraries and SDK.
- It's used for web, cloud, desktop, mobile, games and enterprise software.
- Code compiles to IL, which the CLR JIT-compiles; static typing catches many errors before running.

## Key terms

- **.NET:** The platform for running C# programs.
- **CLR:** Common Language Runtime that executes .NET code.
- **IL:** Intermediate language produced by the compiler.
- **JIT:** Just-in-time compilation to machine code.
- **LTS:** Long-term support release.
