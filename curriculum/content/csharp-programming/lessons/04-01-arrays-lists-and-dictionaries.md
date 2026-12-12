---
title: Arrays, lists and dictionaries
module: 4
position: 1
minutes: 30
objectives:
  - Use arrays, List<T>, Dictionary<TKey,TValue> and HashSet<T>
  - Choose the right collection
  - Iterate and modify collections safely
skills: [csharp-oop-linq]
sources:
  - title: "Microsoft Learn: Collections"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/collections
  - title: "Microsoft Learn: Commonly used collection types"
    url: https://learn.microsoft.com/en-us/dotnet/standard/collections/commonly-used-collection-types
  - title: "Microsoft Learn: Collection expressions"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/operators/collection-expressions
---

## Why this matters

Programs work with groups of things: students, orders, sensor readings. .NET's generic collections are fast and type-safe, but picking the wrong one (searching a list of a million items in a loop, for example) makes programs slow, and modifying a collection the wrong way crashes them.

## Arrays

Fixed size, fast indexed access:

```text
int[] scores = [72, 85, 90];            // collection expression (C# 12)
int[] empty = new int[5];               // five zeros
Console.WriteLine(scores.Length);       // 3
Console.WriteLine(scores[^1]);          // 90
Array.Sort(scores);
int[,] grid = new int[3, 3];            // 2D array
```

## `List<T>`

A resizable array: the everyday collection.

```text
List<string> names = ["Ada", "Grace"];
names.Add("Linus");
names.Insert(0, "Alan");
names.Remove("Grace");
Console.WriteLine(string.Join(", ", names));   // Alan, Ada, Linus
Console.WriteLine(names.Count);                // 3
Console.WriteLine(names.Contains("Ada"));      // True   (searches every item: O(n))
names.Sort();                                  // Ada, Alan, Linus
```

`T` is the element type, so `names.Add(42)` is a compile error, and no casting is needed when reading.

## `Dictionary<TKey, TValue>`

Key-value lookup in (almost) constant time:

```text
var stock = new Dictionary<string, int>
{
    ["apple"] = 10,
    ["pear"] = 4,
};
stock["banana"] = 7;                           // add or replace
stock["apple"] -= 3;

if (stock.TryGetValue("kiwi", out int kiwis))  // safe lookup
    Console.WriteLine(kiwis);
else
    Console.WriteLine("no kiwis");             // no kiwis

foreach (var (fruit, qty) in stock)
    Console.WriteLine($"{fruit}: {qty}");      // apple: 7, pear: 4, banana: 7 (one per line)

// Counting words
var counts = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
foreach (var word in "the cat and The hat".Split(' '))
    counts[word] = counts.GetValueOrDefault(word) + 1;
Console.WriteLine(counts["the"]);              // 2
```

`stock["kiwi"]` for a missing key throws `KeyNotFoundException`: use `TryGetValue` or `GetValueOrDefault`.

## Other collections

| Collection | Use |
| --- | --- |
| `HashSet<T>` | Unique items, fast `Contains`, set operations (`UnionWith`, `IntersectWith`) |
| `Queue<T>` | First in, first out (jobs to process) |
| `Stack<T>` | Last in, first out (undo history) |
| `PriorityQueue<T, TPriority>` | Process by priority (scheduling, Dijkstra) |
| `SortedDictionary` / `SortedSet` | Kept in key order |
| `ConcurrentDictionary`, `Channel<T>` | Shared between threads |
| `ImmutableList`, `FrozenDictionary` | Never-changing data, safe sharing, fast reads |

**Choosing:** need order and index → `List<T>`; lookup by key → `Dictionary`; uniqueness or membership tests → `HashSet`; fixed size known up front → array.

## Interfaces and safe modification

Methods should usually accept the most general interface they need: `IEnumerable<T>` (can be iterated), `IReadOnlyList<T>` / `IReadOnlyCollection<T>` (read-only views), `IList<T>`, `IDictionary<TKey, TValue>`. Return read-only types to stop callers changing your internal lists.

Don't add or remove items while iterating with `foreach`:

```text
var numbers = new List<int> { 1, 2, 3, 4, 5, 6 };
// foreach (var n in numbers) if (n % 2 == 0) numbers.Remove(n);   // InvalidOperationException
numbers.RemoveAll(n => n % 2 == 0);                                  // safe
Console.WriteLine(string.Join(",", numbers));                        // 1,3,5
```

Alternatives: iterate over a copy (`numbers.ToList()`), loop backwards with `for`, or build a new list with LINQ (next lesson).

## Common mistakes

- **`List.Contains` inside loops over large data** (O(n²)); use a HashSet.
- **Indexing dictionaries with missing keys.**
- **Modifying during foreach.**
- **Exposing `List<T>` publicly** so anyone can change it.

## Try it

Given a list of email addresses with duplicates in different letter cases, produce the unique addresses (case-insensitive) in their original order, and a dictionary counting addresses per domain.

Possible answer: `var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase); var unique = new List<string>(); foreach (var e in emails) if (seen.Add(e)) unique.Add(e);` (Add returns false for duplicates); then `var perDomain = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase); foreach (var e in unique) { var d = e[(e.IndexOf('@') + 1)..]; perDomain[d] = perDomain.GetValueOrDefault(d) + 1; }`.

## Summary

- Arrays are fixed-size; `List<T>` grows; `Dictionary` gives fast key lookup; `HashSet` gives uniqueness.
- Choose by access pattern; use TryGetValue and GetValueOrDefault for safe lookups.
- Accept and return interfaces like IEnumerable and IReadOnlyList; don't modify collections during foreach.

## Key terms

- **Generic collection:** A collection with a type parameter such as `List<T>`.
- **Dictionary:** Key-value collection with fast lookup.
- **HashSet:** Collection of unique values.
- **`IEnumerable<T>`:** Interface for anything that can be iterated.
- **Collection expression:** [a, b, c] syntax for creating collections.
