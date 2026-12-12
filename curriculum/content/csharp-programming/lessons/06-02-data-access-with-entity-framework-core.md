---
title: Data access with Entity Framework Core
module: 6
position: 2
minutes: 30
objectives:
  - Model entities and a DbContext
  - Create and apply migrations
  - Query and update data with EF Core
skills: [dotnet-application-development, csharp-oop-linq]
sources:
  - title: "Microsoft Learn: Entity Framework Core overview"
    url: https://learn.microsoft.com/en-us/ef/core/
  - title: "Microsoft Learn: Migrations overview"
    url: https://learn.microsoft.com/en-us/ef/core/managing-schemas/migrations/
  - title: "Microsoft Learn: Efficient querying"
    url: https://learn.microsoft.com/en-us/ef/core/performance/efficient-querying
---

## Why this matters

Almost every API stores data in a database. **Entity Framework Core** (EF Core) is .NET's standard object-relational mapper: you work with C# classes and LINQ, and EF Core generates SQL for SQLite, PostgreSQL, SQL Server or MySQL. Used well it's productive and safe; used carelessly it produces slow queries.

## Packages

```text
dotnet add package Microsoft.EntityFrameworkCore.Sqlite      # or Npgsql.EntityFrameworkCore.PostgreSQL
dotnet add package Microsoft.EntityFrameworkCore.Design
dotnet tool install --global dotnet-ef
```

## Entities and DbContext

```text
using Microsoft.EntityFrameworkCore;

public class Author
{
    public int Id { get; set; }                          // primary key by convention
    public required string Name { get; set; }
    public List<Book> Books { get; set; } = [];          // one author, many books
}

public class Book
{
    public int Id { get; set; }
    public required string Title { get; set; }
    public int Year { get; set; }
    public decimal Price { get; set; }
    public int AuthorId { get; set; }                    // foreign key
    public Author Author { get; set; } = null!;          // navigation property
}

public class LibraryDb(DbContextOptions<LibraryDb> options) : DbContext(options)
{
    public DbSet<Author> Authors => Set<Author>();
    public DbSet<Book> Books => Set<Book>();

    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<Book>().Property(b => b.Title).HasMaxLength(200);
        model.Entity<Book>().Property(b => b.Price).HasPrecision(10, 2);
        model.Entity<Book>().HasIndex(b => b.Title);
    }
}
```

Register it in ASP.NET Core (scoped per request) with the connection string from configuration:

```text
builder.Services.AddDbContext<LibraryDb>(o =>
    o.UseSqlite(builder.Configuration.GetConnectionString("Library")));
// appsettings.json: "ConnectionStrings": { "Library": "Data Source=library.db" }
```

## Migrations

Migrations turn model changes into versioned database schema changes:

```text
dotnet ef migrations add InitialCreate      # generates C# migration files: review and commit them
dotnet ef database update                   # applies pending migrations
dotnet ef migrations script --idempotent    # SQL script for production deployments
```

Every time you change entities, add a new migration. In production, apply migrations as a deployment step (SQL script or migration bundle), not automatically from many app instances.

## Querying and saving

```text
app.MapGet("/books", async (LibraryDb db, int? year) =>
    await db.Books
        .AsNoTracking()                                  // read-only: faster
        .Where(b => year == null || b.Year >= year)
        .OrderBy(b => b.Title)
        .Select(b => new BookDto(b.Id, b.Title, b.Author.Name, b.Price))   // only needed columns
        .Take(100)
        .ToListAsync());

app.MapPost("/authors/{id:int}/books", async (int id, NewBook input, LibraryDb db) =>
{
    var author = await db.Authors.FindAsync(id);
    if (author is null) return Results.NotFound();
    var book = new Book { Title = input.Title, Year = input.Year, Price = input.Price, AuthorId = id };
    db.Books.Add(book);
    await db.SaveChangesAsync();                         // one INSERT, in a transaction
    return Results.Created($"/books/{book.Id}", new BookDto(book.Id, book.Title, author.Name, book.Price));
});

public record BookDto(int Id, string Title, string Author, decimal Price);
public record NewBook(string Title, int Year, decimal Price);
```

The first query becomes SQL similar to:

```text
SELECT b.Id, b.Title, a.Name, b.Price
FROM Books AS b INNER JOIN Authors AS a ON b.AuthorId = a.Id
WHERE @year IS NULL OR b.Year >= @year
ORDER BY b.Title
LIMIT 100
```

Key ideas:

- LINQ on a `DbSet` is translated to SQL and runs **in the database** when you call `ToListAsync`, `FirstOrDefaultAsync`, `CountAsync` and so on.
- Values become **parameters**, protecting against SQL injection (if you write raw SQL, use `FromSql($"... {value}")`, which parameterises interpolated values).
- The context **tracks** loaded entities; change properties and call `SaveChangesAsync` to update. Use `AsNoTracking` for read-only queries.
- Related data: project with `Select` (best), or `Include(b => b.Author)` to load navigation properties.

## Performance pitfalls

- **N+1 queries**: looping over books and accessing `book.Author` with lazy loading issues one query per book; use `Select` projections or `Include`.
- **Loading whole tables** then filtering in memory (calling `ToList()` before `Where`).
- **No paging** on list endpoints.
- **Missing indexes** for columns used in `Where` and `OrderBy`.
- Log generated SQL in development (`o.LogTo(Console.WriteLine)`) to see what runs.

## Common mistakes

- **Returning entities directly from APIs** (exposes internal fields, causes cycles); return DTOs.
- **Long-lived DbContexts** (singletons); they're meant to be short-lived and scoped.
- **Editing applied migrations** instead of adding new ones.
- **Synchronous calls** (`ToList`, `SaveChanges`) in web apps.

## Try it

Write a query returning, for each author, their name, number of books and average price, sorted by number of books descending.

Possible answer:

```text
var stats = await db.Authors
    .Select(a => new
    {
        a.Name,
        BookCount = a.Books.Count,
        AveragePrice = a.Books.Average(b => (decimal?)b.Price) ?? 0
    })
    .OrderByDescending(x => x.BookCount)
    .ToListAsync();
```

(The cast to `decimal?` avoids an error for authors with no books.)

## Summary

- EF Core maps entity classes and a DbContext to database tables; register it as scoped with a configured connection string.
- Migrations version schema changes; review, commit and apply them deliberately.
- LINQ queries become parameterised SQL; project to DTOs, use AsNoTracking, page results and avoid N+1 queries.

## Key terms

- **ORM:** Object-relational mapper.
- **DbContext / DbSet:** Session with the database / a table of entities.
- **Migration:** A versioned schema change.
- **Navigation property:** A reference to related entities.
- **N+1 problem:** One query per item instead of one query overall.
