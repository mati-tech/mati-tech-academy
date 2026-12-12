---
title: Set up .NET and your first program
module: 1
position: 2
minutes: 25
objectives:
  - Install the .NET SDK and an editor
  - Create, build and run a console project
  - Understand the project file and top-level statements
skills: [csharp-fundamentals]
sources:
  - title: "Microsoft Learn: Install .NET"
    url: https://learn.microsoft.com/en-us/dotnet/core/install/
  - title: "Microsoft Learn: dotnet CLI overview"
    url: https://learn.microsoft.com/en-us/dotnet/core/tools/
  - title: "Microsoft Learn: Top-level statements"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/program-structure/top-level-statements
---

## Why this matters

Before writing real programs you need a working setup and an understanding of what the tools create for you. The `dotnet` command is the same on every operating system and in CI pipelines, so learning it pays off everywhere.

## Install

1. Download the **.NET SDK** (current LTS) from dot.net, or use a package manager (`winget install Microsoft.DotNet.SDK.10`, Homebrew, or your Linux distribution's packages).
2. Check: `dotnet --version`.
3. Editor: **Visual Studio Code** with the **C# Dev Kit** extension (all platforms), **Visual Studio** Community (Windows, free for learners) or **JetBrains Rider**.

## Create and run a project

```text
dotnet new console -o HelloApp
cd HelloApp
dotnet run
```

Output:

```text
Hello, World!
```

What was created:

```text
HelloApp/
  HelloApp.csproj    project file: target framework, settings, packages
  Program.cs         your code
  bin/, obj/         build output (don't commit)
```

The project file:

```text
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>
</Project>
```

`ImplicitUsings` imports common namespaces (`System`, `System.IO`, `System.Linq`...) automatically; `Nullable` turns on null-safety warnings (lesson 3.3). Keep both on.

## Top-level statements

`Program.cs` contains just:

```text
Console.WriteLine("Hello, World!");
```

This is **top-level statements**: the compiler wraps your code in a `Main` method for you. Older and larger projects show the full form:

```text
namespace HelloApp;

internal class Program
{
    static void Main(string[] args)
    {
        Console.WriteLine("Hello, World!");
    }
}
```

Both are equivalent; one file per project can use top-level statements.

## A slightly bigger first program

```text
Console.Write("What's your name? ");
string? name = Console.ReadLine();
if (string.IsNullOrWhiteSpace(name)) name = "stranger";

Console.WriteLine($"Hello, {name}! Today is {DateTime.Now:dddd}.");
Console.WriteLine($"Your name has {name.Length} characters.");
```

Example run (typing `Ada` on a Monday):

```text
What's your name? Ada
Hello, Ada! Today is Monday.
Your name has 3 characters.
```

`$"..."` is **string interpolation**; `{DateTime.Now:dddd}` formats the date as the day name. `string?` means the value may be null (ReadLine returns null at end of input).

## Useful commands

| Command | Does |
| --- | --- |
| `dotnet new list` | Show project templates (console, webapi, classlib, xunit...) |
| `dotnet build` | Compile; errors and warnings appear here |
| `dotnet run` | Build and run |
| `dotnet watch` | Rebuild and rerun on changes |
| `dotnet add package <name>` | Add a NuGet package |
| `dotnet new sln` + `dotnet sln add` | Group projects in a solution |
| `dotnet test` | Run tests (lesson 5.3) |
| `dotnet publish -c Release` | Produce deployable output |

Add a `.gitignore` with `dotnet new gitignore`.

## Common mistakes

- **Running commands outside the project folder** ("Couldn't find a project to run").
- **Committing `bin/` and `obj/`.**
- **Ignoring compiler warnings**: they often point to real bugs, especially nullable warnings.
- **Mixing SDK versions** across a team without a `global.json` to pin it.

## Try it

Create a console app that asks for two numbers and prints their sum. (Use `double.Parse` for now; lesson 2.3 shows the safer `TryParse`.)

Possible answer:

```text
Console.Write("First number: ");
double a = double.Parse(Console.ReadLine()!);
Console.Write("Second number: ");
double b = double.Parse(Console.ReadLine()!);
Console.WriteLine($"Sum: {a + b}");
```

## Summary

- Install the .NET SDK and an editor; check with `dotnet --version`.
- `dotnet new console`, `build`, `run`, `watch`, `add package`, `test` and `publish` cover daily work.
- The `.csproj` sets the target framework and features; top-level statements keep small programs short.

## Key terms

- **SDK:** Tools for building .NET apps.
- **Project file (.csproj):** Build settings and dependencies.
- **Top-level statements:** Code without an explicit Main method.
- **String interpolation:** `$"..."` strings with embedded expressions.
- **NuGet:** The .NET package manager.
