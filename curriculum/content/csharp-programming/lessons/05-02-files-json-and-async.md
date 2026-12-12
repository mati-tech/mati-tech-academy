---
title: Files, JSON and async
module: 5
position: 2
minutes: 30
objectives:
  - Read and write files
  - Serialise objects with System.Text.Json
  - Call APIs with HttpClient using async and await
skills: [dotnet-application-development]
sources:
  - title: "Microsoft Learn: File and stream I/O"
    url: https://learn.microsoft.com/en-us/dotnet/standard/io/
  - title: "Microsoft Learn: JSON serialization with System.Text.Json"
    url: https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/overview
  - title: "Microsoft Learn: Asynchronous programming with async and await"
    url: https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/
---

## Why this matters

Real programs save data, read configuration, exchange JSON with web services and must stay responsive while waiting for disks and networks. .NET's file APIs, the fast System.Text.Json serializer and `async`/`await` cover all of these with little code.

## Files and paths

```text
string dir = Path.Combine(AppContext.BaseDirectory, "data");     // portable paths
Directory.CreateDirectory(dir);
string file = Path.Combine(dir, "notes.txt");

File.WriteAllText(file, "first line\n");
File.AppendAllLines(file, ["second line", "third line"]);
string[] lines = File.ReadAllLines(file);
Console.WriteLine(lines.Length);                     // 3

foreach (string line in File.ReadLines(file))        // streams line by line: good for big files
    Console.WriteLine(line.ToUpper());

bool exists = File.Exists(file);
string[] csvFiles = Directory.GetFiles(dir, "*.csv");
```

`ReadAllText`/`ReadAllLines` load everything into memory; `ReadLines` and `StreamReader` read gradually. Each has an async version (`ReadAllTextAsync`...).

## JSON

```text
using System.Text.Json;

public record Book(string Title, string Author, int Year, string[] Tags);

var books = new List<Book>
{
    new("Dune", "Frank Herbert", 1965, ["sci-fi"]),
    new("Emma", "Jane Austen", 1815, ["classic", "romance"]),
};

var options = new JsonSerializerOptions
{
    WriteIndented = true,
    PropertyNamingPolicy = JsonNamingPolicy.CamelCase,   // Title -> "title"
};

string json = JsonSerializer.Serialize(books, options);
await File.WriteAllTextAsync("books.json", json);

List<Book>? loaded = JsonSerializer.Deserialize<List<Book>>(
    await File.ReadAllTextAsync("books.json"), options);
Console.WriteLine(loaded![1].Author);                   // Jane Austen
```

The first object in `books.json` looks like:

```text
  {
    "title": "Dune",
    "author": "Frank Herbert",
    "year": 1965,
    "tags": [
      "sci-fi"
    ]
  },
```

Attributes customise mapping: `[JsonPropertyName("published")]`, `[JsonIgnore]`. Invalid JSON throws `JsonException`; `Deserialize` returns null for the JSON literal `null`, so handle it. For maximum performance and Native AOT, use **source-generated** serializers (`JsonSerializerContext`).

## async and await

Waiting for I/O shouldn't block a thread. An `async` method returns a `Task` (or `Task<T>`); `await` pauses the method until the task completes, freeing the thread to do other work.

```text
using System.Net.Http.Json;

public record Repo(string Name, int Stargazers_Count);

using var http = new HttpClient
{
    BaseAddress = new Uri("https://api.github.com/"),
    Timeout = TimeSpan.FromSeconds(10),
};
http.DefaultRequestHeaders.UserAgent.ParseAdd("mati-tech-academy-demo");

async Task<Repo?> GetRepoAsync(string fullName, CancellationToken ct = default)
{
    using var response = await http.GetAsync($"repos/{fullName}", ct);
    if (response.StatusCode == System.Net.HttpStatusCode.NotFound) return null;
    response.EnsureSuccessStatusCode();                     // throws for other errors
    return await response.Content.ReadFromJsonAsync<Repo>(cancellationToken: ct);
}

// Run requests concurrently, not one after another
string[] names = ["dotnet/runtime", "dotnet/aspnetcore"];
Repo?[] repos = await Task.WhenAll(names.Select(n => GetRepoAsync(n)));
foreach (var repo in repos)
    Console.WriteLine($"{repo?.Name}: {repo?.Stargazers_Count:N0} stars");
```

Key rules:

- **Async all the way**: an async method should be awaited by its caller; never block with `.Result` or `.Wait()` (deadlocks and wasted threads).
- Name async methods with the `Async` suffix and accept a **`CancellationToken`** so callers can cancel.
- `Task.WhenAll` runs independent operations concurrently; `Task.WhenAny` for "first to finish" or timeouts.
- Reuse `HttpClient` (one per application, or `IHttpClientFactory` in ASP.NET Core); creating one per request exhausts sockets.
- `async void` only for event handlers; otherwise return `Task`.
- CPU-heavy work isn't made faster by async; use `Task.Run` or `Parallel.ForEachAsync` for that.

## Common mistakes

- **`.Result` / `.Wait()`** on tasks.
- **Forgetting `await`**, so errors are lost and work isn't finished.
- **New HttpClient per request.**
- **Hard-coded paths** like `C:\Users\...` instead of Path.Combine and configuration.

## Try it

Write `async Task<int> CountWordsAsync(string path)` that streams a text file line by line asynchronously and counts words.

Possible answer:

```text
async Task<int> CountWordsAsync(string path, CancellationToken ct = default)
{
    int count = 0;
    await foreach (string line in File.ReadLinesAsync(path, ct))
        count += line.Split(' ', StringSplitOptions.RemoveEmptyEntries).Length;
    return count;
}
```

## Summary

- Use File, Directory and Path for files; stream big files.
- System.Text.Json serialises records and classes with naming options and attributes.
- async/await with Task keeps I/O non-blocking; await all the way, pass CancellationTokens, use Task.WhenAll and a shared HttpClient.

## Key terms

- **Serialization:** Converting objects to text (JSON) and back.
- **Task:** Represents an asynchronous operation.
- **async / await:** Keywords for writing asynchronous code.
- **CancellationToken:** Signals that an operation should stop.
- **HttpClient:** .NET class for HTTP requests.
