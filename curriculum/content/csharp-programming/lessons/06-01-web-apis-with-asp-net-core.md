---
title: Web APIs with ASP.NET Core
module: 6
position: 1
minutes: 30
objectives:
  - Build minimal API endpoints
  - Use dependency injection and configuration
  - Validate input and return correct status codes
skills: [dotnet-application-development]
sources:
  - title: "Microsoft Learn: Minimal APIs overview"
    url: https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis/overview
  - title: "Microsoft Learn: Dependency injection in ASP.NET Core"
    url: https://learn.microsoft.com/en-us/aspnet/core/fundamentals/dependency-injection
  - title: "Microsoft Learn: Configuration in ASP.NET Core"
    url: https://learn.microsoft.com/en-us/aspnet/core/fundamentals/configuration/
---

## Why this matters

ASP.NET Core powers many company back ends: mobile app APIs, web shops, internal services. It's fast, cross-platform and runs well in containers. With **minimal APIs** you can build a clean HTTP API in one file, then grow it with dependency injection, configuration, validation and OpenAPI documentation.

## Create and run

```text
dotnet new webapi -o TodoApi
cd TodoApi
dotnet run          # listens on http://localhost:5xxx (see the console)
```

## A minimal API

```text
var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSingleton<ITodoStore, InMemoryTodoStore>();   // dependency injection
builder.Services.AddOpenApi();                                     // OpenAPI document
builder.Services.AddProblemDetails();                              // standard error responses

var app = builder.Build();
if (app.Environment.IsDevelopment()) app.MapOpenApi();             // /openapi/v1.json
app.UseExceptionHandler();

var todos = app.MapGroup("/todos");

todos.MapGet("/", (ITodoStore store) => store.All());

todos.MapGet("/{id:int}", (int id, ITodoStore store) =>
    store.Find(id) is { } todo ? Results.Ok(todo) : Results.NotFound());

todos.MapPost("/", (CreateTodo input, ITodoStore store) =>
{
    if (string.IsNullOrWhiteSpace(input.Title) || input.Title.Length > 200)
        return Results.ValidationProblem(new Dictionary<string, string[]>
        {
            ["title"] = ["Title is required and must be at most 200 characters."]
        });
    Todo created = store.Add(input.Title.Trim());
    return Results.Created($"/todos/{created.Id}", created);
});

todos.MapPut("/{id:int}/done", (int id, ITodoStore store) =>
    store.MarkDone(id) ? Results.NoContent() : Results.NotFound());

todos.MapDelete("/{id:int}", (int id, ITodoStore store) =>
    store.Remove(id) ? Results.NoContent() : Results.NotFound());

app.Run();

public record Todo(int Id, string Title, bool Done);
public record CreateTodo(string Title);

public interface ITodoStore
{
    IEnumerable<Todo> All();
    Todo? Find(int id);
    Todo Add(string title);
    bool MarkDone(int id);
    bool Remove(int id);
}

public class InMemoryTodoStore : ITodoStore
{
    private readonly List<Todo> _items = [];
    private int _nextId = 1;
    private readonly Lock _lock = new();             // requests run concurrently

    public IEnumerable<Todo> All() { lock (_lock) return _items.ToList(); }
    public Todo? Find(int id) { lock (_lock) return _items.FirstOrDefault(t => t.Id == id); }
    public Todo Add(string title)
    {
        lock (_lock) { var t = new Todo(_nextId++, title, false); _items.Add(t); return t; }
    }
    public bool MarkDone(int id)
    {
        lock (_lock)
        {
            int i = _items.FindIndex(t => t.Id == id);
            if (i < 0) return false;
            _items[i] = _items[i] with { Done = true };
            return true;
        }
    }
    public bool Remove(int id) { lock (_lock) return _items.RemoveAll(t => t.Id == id) > 0; }
}
```

Trying it with curl:

```text
curl -X POST localhost:5000/todos -H "Content-Type: application/json" -d '{"title":"Learn EF Core"}'
{"id":1,"title":"Learn EF Core","done":false}        (201 Created, Location: /todos/1)

curl -i localhost:5000/todos/99
HTTP/1.1 404 Not Found
```

How it works:

- **Route handlers** are lambdas; parameters are **bound** automatically: route values (`{id:int}`), JSON body (`CreateTodo`), query strings, headers, and **services** from dependency injection (`ITodoStore`).
- **Results** helpers produce correct status codes: `Ok` 200, `Created` 201, `NoContent` 204, `ValidationProblem` 400, `NotFound` 404. JSON uses camelCase automatically.
- **Middleware** (`UseExceptionHandler`, authentication, CORS, rate limiting) wraps every request in order.

## Dependency injection

ASP.NET Core creates services for you. Register them with a **lifetime**:

| Lifetime | One instance per | Typical use |
| --- | --- | --- |
| `AddSingleton` | application | caches, in-memory stores, configuration objects |
| `AddScoped` | HTTP request | database contexts (EF Core), unit of work |
| `AddTransient` | every injection | lightweight stateless services |

Depend on interfaces, so implementations can change (in-memory today, database tomorrow) and tests can replace them.

## Configuration

Settings come from `appsettings.json`, `appsettings.{Environment}.json`, environment variables and command-line arguments (later sources override earlier ones). Bind sections to typed classes:

```text
// appsettings.json:  "Shop": { "MaxItemsPerOrder": 50 }
builder.Services.Configure<ShopOptions>(builder.Configuration.GetSection("Shop"));
// inject IOptions<ShopOptions> where needed
public class ShopOptions { public int MaxItemsPerOrder { get; set; } = 20; }
```

Secrets: **User Secrets** in development (`dotnet user-secrets set ...`), environment variables or a vault (Azure Key Vault) in production; never in `appsettings.json` in Git.

## Going further

Controllers (`[ApiController]`) for larger APIs, validation libraries (FluentValidation or data annotations), authentication with JWT bearer tokens, `ILogger<T>` logging, health checks (`/health`), rate limiting, and deployment in Docker containers.

## Common mistakes

- **Returning 200 for everything**, including errors.
- **Non-thread-safe singletons** (requests run in parallel).
- **Business logic inside route lambdas**; move it into services.
- **Secrets in appsettings.json** committed to Git.

## Try it

Add an endpoint `GET /todos/search?text=...` returning todos whose title contains the text (case-insensitive), and `400` if text is empty.

Possible answer: `todos.MapGet("/search", (string? text, ITodoStore store) => string.IsNullOrWhiteSpace(text) ? Results.BadRequest(new { error = "text is required" }) : Results.Ok(store.All().Where(t => t.Title.Contains(text, StringComparison.OrdinalIgnoreCase))));` (the query string binds to the `text` parameter).

## Summary

- Minimal APIs map HTTP methods and routes to handlers with automatic binding and Results helpers.
- Dependency injection provides services with singleton, scoped or transient lifetimes.
- Configuration layers appsettings, environment variables and secrets; return correct status codes and keep logic in services.

## Key terms

- **Minimal API:** Lightweight endpoint definitions in ASP.NET Core.
- **Route handler:** The function that handles a request.
- **Model binding:** Filling handler parameters from the request.
- **Dependency injection:** The framework providing services to code that needs them.
- **Middleware:** Components that process every request in a pipeline.
