---
title: Strings, input and formatting
module: 2
position: 3
minutes: 30
objectives:
  - Work with strings, interpolation and StringBuilder
  - Read and parse user input safely with TryParse
  - Format numbers, dates and cultures
skills: [csharp-fundamentals]
sources:
  - title: "Microsoft Learn: Strings"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/strings/
  - title: "Microsoft Learn: Standard numeric format strings"
    url: https://learn.microsoft.com/en-us/dotnet/standard/base-types/standard-numeric-format-strings
  - title: "Microsoft Learn: Globalization and localization"
    url: https://learn.microsoft.com/en-us/dotnet/core/extensions/globalization
---

## Why this matters

Almost every program reads text and produces text: names, prices, dates, reports, file contents. User input is often wrong ("12,5", "abc", empty), and the same number looks different in Berlin, Moscow and New York. Handling strings and parsing robustly is what separates a toy from a usable program.

## Strings

Strings are **immutable** sequences of characters; every "change" creates a new string.

```text
string name = "  Ada Lovelace  ";
string clean = name.Trim();                          // "Ada Lovelace"
Console.WriteLine(clean.ToUpper());                  // ADA LOVELACE
Console.WriteLine(clean.Length);                     // 12
Console.WriteLine(clean.Contains("love", StringComparison.OrdinalIgnoreCase)); // True
Console.WriteLine(clean.Replace("Ada", "Augusta"));  // Augusta Lovelace
Console.WriteLine(clean[0]);                         // A
Console.WriteLine(clean[^1]);                        // e   (index from the end)
Console.WriteLine(clean[4..]);                       // Lovelace   (range)
string[] parts = "red,green,blue".Split(',');        // ["red", "green", "blue"]
Console.WriteLine(string.Join(" | ", parts));        // red | green | blue
```

Literals: `"Line 1\nLine 2"` (escapes), `@"C:\temp\file.txt"` (verbatim: no escapes), and **raw strings** for JSON or multi-line text:

```text
string json = """
    { "name": "Ada", "age": 36 }
    """;
```

Comparing: `a == b` compares content; for case-insensitive comparisons use `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)`. Check emptiness with `string.IsNullOrWhiteSpace(s)`.

## Building strings efficiently

Concatenating in a loop creates many temporary strings. `StringBuilder` builds text in place:

```text
var sb = new StringBuilder();          // using System.Text;
for (int i = 1; i <= 3; i++)
    sb.AppendLine($"Row {i}");
string report = sb.ToString();
```

## Reading input safely

`int.Parse` throws `FormatException` on bad input. `TryParse` returns `false` instead, so you can ask again:

```text
int ReadInt(string prompt, int min, int max)
{
    while (true)
    {
        Console.Write(prompt);
        string? text = Console.ReadLine();
        if (int.TryParse(text, out int value) && value >= min && value <= max)
            return value;
        Console.WriteLine($"Please enter a whole number from {min} to {max}.");
    }
}

int age = ReadInt("Age: ", 0, 130);
```

Example run:

```text
Age: abc
Please enter a whole number from 0 to 130.
Age: 200
Please enter a whole number from 0 to 130.
Age: 36
```

Every type has `TryParse`: `double.TryParse`, `decimal.TryParse`, `DateTime.TryParse`, `Enum.TryParse`, `Guid.TryParse`.

## Formatting and cultures

Format strings control how values appear:

```text
using System.Globalization;
var inv = CultureInfo.InvariantCulture;
decimal price = 1234.5m;
Console.WriteLine(price.ToString("F2", inv));         // 1234.50
Console.WriteLine(price.ToString("N2", inv));         // 1,234.50
Console.WriteLine(0.256.ToString("P1", inv));         // 25.6 %
Console.WriteLine(42.ToString("D5", inv));            // 00042
Console.WriteLine($"{"Item",-10}|{"Qty",5}");         // Item      |  Qty   (alignment)

var date = new DateTime(2026, 3, 14, 9, 5, 0);
Console.WriteLine(date.ToString("yyyy-MM-dd HH:mm", inv));                       // 2026-03-14 09:05
Console.WriteLine(price.ToString("N2", CultureInfo.GetCultureInfo("de-DE")));     // 1.234,50
Console.WriteLine(price.ToString("C", CultureInfo.GetCultureInfo("en-US")));      // $1,234.50
```

**Culture matters**: by default, parsing and formatting use the computer's current culture, so `double.Parse("1.5")` gives 15 on a German machine (where the comma is the decimal separator). Rules:

- Show values to **people** in their culture.
- Store and exchange data (files, APIs, logs) in **InvariantCulture** and ISO formats (`yyyy-MM-dd`, `DateTimeOffset` with `"O"`).
- Pass the culture explicitly when parsing machine data: `double.Parse(text, CultureInfo.InvariantCulture)`.

## Common mistakes

- **`Parse` on user input** without handling failure.
- **Culture bugs** when reading CSV files with decimal numbers.
- **String concatenation in big loops** instead of StringBuilder.
- **`ToLower()` for comparisons** instead of a StringComparison option.

## Try it

Write a program that reads lines like `apple;3;0.40` (name; quantity; unit price using a dot) until an empty line, skips invalid lines with a warning, and prints a receipt with aligned columns and a total.

Possible answer: loop over `Console.ReadLine()`; stop on `string.IsNullOrWhiteSpace`; `Split(';')`; check there are 3 parts; `int.TryParse(parts[1], out var qty)` and `decimal.TryParse(parts[2], NumberStyles.Number, CultureInfo.InvariantCulture, out var price)`; add `qty * price` to the total; print with `$"{name,-12}{qty,5}{lineTotal,10:F2}"` and finally the total.

## Summary

- Strings are immutable: use methods like Trim, Split, Replace, indexes and ranges; StringBuilder for building.
- Use TryParse in loops to read input robustly.
- Format with format strings; display in the user's culture, store and parse data with InvariantCulture.

## Key terms

- **Immutable:** Cannot be changed after creation.
- **TryParse:** Parsing that returns false instead of throwing.
- **StringBuilder:** Mutable buffer for building strings.
- **Format string:** Codes such as F2, N2, P1 controlling display.
- **CultureInfo:** Language and region formatting rules.
