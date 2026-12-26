---
title: Local data with Room and DataStore
module: 4
position: 1
minutes: 45
objectives:
  - Model data with Room entities and DAOs
  - Migrate schemas safely
  - Store preferences with DataStore
skills: [android-app-architecture, android-data-quality-release]
sources:
  - title: "Android Developers: Save data in a local database using Room"
    url: https://developer.android.com/training/data-storage/room
  - title: "Android Developers: Migrate your Room database"
    url: https://developer.android.com/training/data-storage/room/migrating-db-versions
  - title: "Android Developers: DataStore"
    url: https://developer.android.com/topic/libraries/architecture/datastore
---

## Why this matters

Users expect apps to open instantly with their data, work on the underground or in a basement, and never lose what they entered. That requires local storage. **Room** is Jetpack's layer over SQLite: you define tables as Kotlin classes and queries as annotated functions, and Room checks your SQL at compile time and returns `Flow`s that update the UI when data changes. **DataStore** stores small key-value or typed settings. The hardest part isn't the first version; it's **migrating** users' existing databases when your schema changes in version 2, 3 and 10, without losing anything.

## Room in Kotlin

```kotlin
@Entity(tableName = "orders", indices = [Index("customerId"), Index("status")])
data class OrderEntity(
    @PrimaryKey val id: Long,
    val customerId: Long,
    val totalCents: Int,
    val status: String,                 // "open", "shipped", "cancelled"
    val updatedAt: Long,
)

@Dao
interface OrderDao {
    @Query("SELECT * FROM orders WHERE status = :status ORDER BY updatedAt DESC")
    fun observeByStatus(status: String): Flow<List<OrderEntity>>     // emits again whenever the table changes

    @Upsert suspend fun upsertAll(orders: List<OrderEntity>)
    @Query("DELETE FROM orders WHERE status = 'cancelled' AND updatedAt < :before") suspend fun purgeCancelled(before: Long): Int
}

@Database(entities = [OrderEntity::class], version = 2, exportSchema = true)
abstract class AppDatabase : RoomDatabase() { abstract fun orders(): OrderDao }

val MIGRATION_1_2 = object : Migration(1, 2) {
    override fun migrate(db: SupportSQLiteDatabase) {
        db.execSQL("ALTER TABLE orders ADD COLUMN status TEXT NOT NULL DEFAULT 'open'")
        db.execSQL("CREATE INDEX IF NOT EXISTS index_orders_status ON orders(status)")
    }
}
```

Room uses KSP to generate the implementation; `exportSchema = true` writes each version's schema to JSON so you can test migrations and review schema changes in code review. Room 2.7 and later also support Kotlin Multiplatform.

## Migrations and indexes in SQLite

Room is SQLite underneath, so the SQL can be tried directly. The example creates the version 1 table with existing user data, applies the version 2 migration, verifies the schema and data, then compares the query plan for the status query with and without the index:

```python
import sqlite3, time, random
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY NOT NULL, customerId INTEGER NOT NULL, totalCents INTEGER NOT NULL, updatedAt INTEGER NOT NULL)")
db.execute("CREATE INDEX index_orders_customerId ON orders(customerId)")
random.seed(1)
db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", [(i, random.randint(1, 500), random.randint(100, 20000), i) for i in range(1, 50001)])
db.execute("PRAGMA user_version = 1")
print("version", db.execute("PRAGMA user_version").fetchone()[0], "rows", db.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
def migrate_1_2(db):                                     # the same statements as MIGRATION_1_2
    db.execute("ALTER TABLE orders ADD COLUMN status TEXT NOT NULL DEFAULT 'open'")
    db.execute("UPDATE orders SET status = 'shipped' WHERE id % 3 = 0")    # (only for this demo: give some rows another status)
    db.execute("PRAGMA user_version = 2")
migrate_1_2(db)
cols = [(r[1], r[2], r[3], r[4]) for r in db.execute("PRAGMA table_info(orders)")]
print("columns after migration:", cols)
print("rows kept:", db.execute("SELECT COUNT(*) FROM orders").fetchone()[0], "| by status:", db.execute("SELECT status, COUNT(*) FROM orders GROUP BY status").fetchall())
q = "SELECT * FROM orders WHERE status = 'open' ORDER BY updatedAt DESC LIMIT 50"
def timed():
    t = time.perf_counter()
    for _ in range(50): db.execute(q).fetchall()
    return (time.perf_counter() - t) / 50 * 1000
print("plan without index:", [r[3] for r in db.execute("EXPLAIN QUERY PLAN " + q)], f"{timed():.2f} ms")
db.execute("CREATE INDEX index_orders_status_updatedAt ON orders(status, updatedAt)")
print("plan with index:   ", [r[3] for r in db.execute("EXPLAIN QUERY PLAN " + q)], f"{timed():.2f} ms")
```

```text
version 1 rows 50000
columns after migration: [('id', 'INTEGER', 1, None), ('customerId', 'INTEGER', 1, None), ('totalCents', 'INTEGER', 1, None), ('updatedAt', 'INTEGER', 1, None), ('status', 'TEXT', 1, "'open'")]
rows kept: 50000 | by status: [('open', 33334), ('shipped', 16666)]
plan without index: ['SCAN orders', 'USE TEMP B-TREE FOR ORDER BY'] 6.32 ms
plan with index:    ['SEARCH orders USING INDEX index_orders_status_updatedAt (status=?)'] 0.03 ms
```

The migration added the column with a default, so all 50,000 existing rows survived and have a valid status. Without a suitable index, the "open orders, newest first" query scans the table and sorts with a temporary B-tree; a composite index on `(status, updatedAt)` lets SQLite read rows already in order, which is much faster (exact times depend on the device). Add indexes for the queries your screens actually run, and keep migrations in tests with Room's `MigrationTestHelper`.

## Migration rules

- Never ship a schema change without a migration (or users' data is lost); `fallbackToDestructiveMigration()` is only for caches.
- Write and test migrations for every version step; `AutoMigration` handles simple changes (new columns, tables) declared with annotations.
- Keep exported schemas in version control.
- Large transformations: create a new table, copy data, drop the old one, rename, all inside the migration's transaction.

## DataStore

For settings and small state, **Preferences DataStore** (key-value) or **Proto DataStore** (typed, with a schema) replace `SharedPreferences`: asynchronous with coroutines and Flow, transactional updates, no blocking reads on the main thread.

```kotlin
val Context.settings by preferencesDataStore(name = "settings")
val DARK_MODE = booleanPreferencesKey("dark_mode")
val darkMode: Flow<Boolean> = context.settings.data.map { it[DARK_MODE] ?: false }
suspend fun setDarkMode(on: Boolean) = context.settings.edit { it[DARK_MODE] = on }
```

## Common mistakes

- **Destructive migration** in production for user data.
- **Database work on the main thread** (Room forbids it by default).
- **Missing indexes** for list queries, or too many indexes slowing writes.
- **Storing large blobs** (images) in the database instead of files with paths.
- **`SharedPreferences` with `commit()` on the main thread.**

## Try it

Version 3 of your app splits `customerName` into `firstName` and `lastName`. Describe the migration.

Possible answer: in `Migration(2, 3)`, add `firstName` and `lastName` columns with defaults (or create a new table with the new schema), fill them from `customerName` (splitting on the first space in SQL with `substr` and `instr`, or in Kotlin by reading and updating rows in batches), then, if removing `customerName`, create a new table without it, copy the data, drop the old table and rename; update the entity and DAO; test with `MigrationTestHelper` from the exported version 2 schema using real-looking data (names without spaces, with several spaces, empty).

## Summary

- Room maps Kotlin entities and DAOs to SQLite with compile-time checked SQL and Flow-based observation.
- Every schema change needs a tested migration; index the queries your screens run.
- Use DataStore for settings and small typed state instead of SharedPreferences.

## Key terms

- **Entity:** A Kotlin class mapped to a database table.
- **DAO:** Data access object, an interface with annotated queries.
- **Migration:** Code that upgrades a database from one schema version to the next.
- **Index:** A data structure that speeds up queries on given columns.
- **DataStore:** Jetpack's asynchronous storage for preferences and small typed data.
