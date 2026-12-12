---
title: Unit testing with xUnit
module: 5
position: 3
minutes: 30
objectives:
  - Write unit tests with xUnit
  - Use theories and test data
  - Isolate dependencies with interfaces and fakes
skills: [dotnet-application-development, testing-basics]
sources:
  - title: "Microsoft Learn: Unit testing C# with xUnit"
    url: https://learn.microsoft.com/en-us/dotnet/core/testing/unit-testing-with-dotnet-test
  - title: "xUnit.net documentation"
    url: https://xunit.net/
  - title: "Microsoft Learn: Unit testing best practices"
    url: https://learn.microsoft.com/en-us/dotnet/core/testing/unit-testing-best-practices
---

## Why this matters

Tests let you change code without fear: run them and know in seconds whether something broke. In .NET teams, pull requests are expected to include tests, and CI pipelines run `dotnet test` on every change. xUnit is the most popular test framework in modern .NET (NUnit and MSTest are alternatives with similar ideas).

## Setting up

```text
dotnet new sln -n Shop
dotnet new classlib -o Shop.Core
dotnet new xunit -o Shop.Tests
dotnet sln add Shop.Core Shop.Tests
dotnet add Shop.Tests reference Shop.Core
dotnet test
```

Keep production code in a class library and tests in a separate project that references it.

## Code to test

```text
namespace Shop.Core;

public interface IDiscountRepository
{
    decimal? GetPercent(string code);
}

public class PriceCalculator(IDiscountRepository discounts)
{
    public decimal Total(IEnumerable<(decimal Price, int Qty)> lines, string? code = null)
    {
        decimal subtotal = 0;
        foreach (var (price, qty) in lines)
        {
            if (qty <= 0) throw new ArgumentOutOfRangeException(nameof(lines), "Quantity must be positive");
            subtotal += price * qty;
        }
        decimal percent = code is null ? 0 : discounts.GetPercent(code) ?? 0;
        return Math.Round(subtotal * (1 - percent / 100), 2);
    }
}
```

## Tests

```text
using Shop.Core;

public class FakeDiscounts : IDiscountRepository          // hand-written fake
{
    public decimal? GetPercent(string code) => code == "SAVE10" ? 10 : null;
}

public class PriceCalculatorTests
{
    private readonly PriceCalculator _calc = new(new FakeDiscounts());

    [Fact]
    public void Total_AddsPriceTimesQuantity()
    {
        // Arrange
        var lines = new[] { (2.50m, 2), (1.00m, 3) };
        // Act
        decimal total = _calc.Total(lines);
        // Assert
        Assert.Equal(8.00m, total);
    }

    [Fact]
    public void Total_EmptyCart_IsZero() => Assert.Equal(0m, _calc.Total([]));

    [Theory]
    [InlineData("SAVE10", 90.00)]
    [InlineData("UNKNOWN", 100.00)]
    [InlineData(null, 100.00)]
    public void Total_AppliesDiscountCodes(string? code, double expected)
    {
        decimal total = _calc.Total([(100m, 1)], code);
        Assert.Equal((decimal)expected, total);
    }

    [Fact]
    public void Total_RejectsZeroQuantity()
    {
        var ex = Assert.Throws<ArgumentOutOfRangeException>(() => _calc.Total([(5m, 0)]));
        Assert.Contains("positive", ex.Message);
    }
}
```

`dotnet test` output (summary):

```text
Passed!  - Failed: 0, Passed: 6, Skipped: 0, Total: 6
```

- `[Fact]`: one test. `[Theory]` with `[InlineData]` (or `[MemberData]`): the same test with several inputs (attribute arguments can't be `decimal`, hence `double` and a cast).
- xUnit creates a **new test class instance per test**, so fields are fresh each time; use the constructor for setup and `IDisposable` for cleanup.
- Assertions: `Assert.Equal`, `True`/`False`, `Null`/`NotNull`, `Contains`, `Throws`/`ThrowsAsync`, `Collection`. Many teams use **FluentAssertions**-style libraries (or Shouldly) for readable messages.
- Async tests: `public async Task Name() { ... await ...; }`.

## Isolating dependencies

`PriceCalculator` depends on the `IDiscountRepository` interface, so tests pass a fake instead of a real database. Options:

- **Hand-written fakes** (above): simple and explicit.
- **Mocking libraries** such as **NSubstitute** or **Moq**: `var repo = Substitute.For<IDiscountRepository>(); repo.GetPercent("X").Returns(25m);` and verify calls with `repo.Received().GetPercent("X")`.
- For time, inject `TimeProvider` instead of calling `DateTime.Now` directly, so tests can control it.

## What and how much to test

- Business rules, calculations, parsing, edge cases (empty, zero, negative, maximum, null).
- Each test: one behaviour, a name saying what's expected (`Method_Scenario_Result`), no dependence on other tests or test order.
- Coverage (`dotnet test --collect:"XPlat Code Coverage"`) shows untested code; aim for meaningful tests, not a number.
- **Integration tests** (ASP.NET Core with `WebApplicationFactory`, databases with Testcontainers) check components together; keep most tests fast unit tests.

## Common mistakes

- **Testing private methods** instead of public behaviour.
- **Tests that call real databases or web APIs** in unit tests (slow, flaky).
- **`DateTime.Now` and randomness** inside code under test.
- **Several unrelated assertions** in one test, hiding which behaviour broke.

## Try it

Write xUnit tests for a `PasswordValidator.IsValid(string password)` requiring at least 8 characters, a digit and an uppercase letter. Use a Theory.

Possible answer: `[Theory] [InlineData("Passw0rd", true)] [InlineData("password1", false)] [InlineData("PASSWORD", false)] [InlineData("Pa1", false)] [InlineData("", false)] public void IsValid_ChecksRules(string pw, bool expected) => Assert.Equal(expected, PasswordValidator.IsValid(pw));` plus a `[Fact]` that null throws ArgumentNullException (or returns false, depending on your design).

## Summary

- Create xUnit test projects referencing your class library; run with `dotnet test`.
- Use Facts and Theories with Arrange-Act-Assert and clear names; assert exceptions with Throws.
- Depend on interfaces so tests can use fakes or mocks; keep unit tests fast and deterministic.

## Key terms

- **xUnit:** A popular .NET test framework.
- **Fact / Theory:** A single test / a test run with several data sets.
- **Arrange-Act-Assert:** Structure of a test.
- **Fake / mock:** Test replacements for real dependencies.
- **TimeProvider:** Injectable source of time for testable code.
