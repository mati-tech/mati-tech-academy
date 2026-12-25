---
title: "Case study: tuning a slow API"
module: 6
position: 1
minutes: 45
objectives:
  - Apply the full method to a slow service
  - Prioritise fixes by impact
  - Verify improvements
skills: [performance-testing, performance-diagnosis, performance-tuning-capacity]
sources:
  - title: "Brendan Gregg: Systems Performance (2nd ed.)"
    url: https://www.brendangregg.com/systems-performance-2nd-edition-book.html
  - title: "OpenTelemetry documentation: traces"
    url: https://opentelemetry.io/docs/concepts/signals/traces/
  - title: "Markus Winand: Use The Index, Luke"
    url: https://use-the-index-luke.com/
---

## Why this matters

Real performance work combines everything: a complaint, measurements, a hypothesis, profiling, a fix, verification and a report. This case follows a typical journey with an "order history" endpoint whose p95 has crept above its target. The fixes are ordinary (an N+1 query, a missing index, a repeated computation), which is exactly the point: most performance wins are ordinary once you've measured.

## The situation

The `GET /customers/{id}/orders` endpoint of a shop backend has an SLO of p95 < 200 ms. Since a new "order details" feature, p95 has been about 900 ms for customers with long histories, and the database CPU has doubled. Traces show many database spans per request.

## Investigation and fixes

We reproduce it with SQLite, adding 0.5 ms per query to stand in for the network round trip to a database server, and measure each version on a sample of customers:

```python
import sqlite3, random, time, json, statistics
random.seed(7)
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER, created TEXT, status TEXT);
CREATE TABLE order_items(id INTEGER PRIMARY KEY, order_id INTEGER, product_id INTEGER, qty INTEGER, price REAL);
CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, category TEXT);
""")
db.executemany("INSERT INTO products VALUES (?,?,?)", [(i, f"Product {i}", random.choice("ABCDE")) for i in range(5000)])
orders, items, oid, iid = [], [], 0, 0
for c in range(3000):
    for _ in range(random.choice([2, 5, 10, 40, 120])):
        orders.append((oid, c, f"2026-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}", "shipped"))
        for _ in range(random.randint(1, 4)):
            items.append((iid, oid, random.randrange(5000), random.randint(1, 3), round(random.uniform(2, 90), 2))); iid += 1
        oid += 1
db.executemany("INSERT INTO orders VALUES (?,?,?,?)", orders); db.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)", items)
print(f"{len(orders):,} orders, {len(items):,} items")

QUERIES = [0]
def q(sql, args=()):
    QUERIES[0] += 1; time.sleep(0.0005)                       # simulated network round trip
    return db.execute(sql, args).fetchall()

def v1(cust):                                                  # original: N+1 for items and products, no indexes
    out = []
    for o_id, created in q("SELECT id, created FROM orders WHERE customer_id=? ORDER BY created DESC", (cust,)):
        lines = []
        for pid, qty, price in q("SELECT product_id, qty, price FROM order_items WHERE order_id=?", (o_id,)):
            name = q("SELECT name FROM products WHERE id=?", (pid,))[0][0]
            lines.append({"product": name, "qty": qty, "price": price})
        out.append({"id": o_id, "created": created, "total": round(sum(l["qty"] * l["price"] for l in lines), 2), "lines": lines})
    return json.dumps(out)

def v3(cust):                                                  # fixed: one joined query, grouped in the application
    rows = q("""SELECT o.id, o.created, i.qty, i.price, p.name FROM orders o
                JOIN order_items i ON i.order_id = o.id JOIN products p ON p.id = i.product_id
                WHERE o.customer_id = ? ORDER BY o.created DESC, o.id, i.id""", (cust,))
    out, cur = [], None
    for o_id, created, qty, price, name in rows:
        if cur is None or cur["id"] != o_id:
            cur = {"id": o_id, "created": created, "total": 0.0, "lines": []}; out.append(cur)
        cur["lines"].append({"product": name, "qty": qty, "price": price}); cur["total"] += qty * price
    for o in out: o["total"] = round(o["total"], 2)
    return json.dumps(out)

sample = random.sample(range(3000), 40)
def measure(label, f):
    QUERIES[0] = 0; times = []
    for c in sample:
        t0 = time.perf_counter(); f(c); times.append(time.perf_counter() - t0)
    times.sort()
    print(f"{label:40} p50 {statistics.median(times) * 1e3:7.1f} ms  p95 {times[int(0.95 * len(times))] * 1e3:7.1f} ms  "
          f"queries/request {QUERIES[0] / len(sample):6.1f}")

measure("v1 original (N+1, no indexes)", v1)
db.executescript("CREATE INDEX ix_orders_customer ON orders(customer_id); CREATE INDEX ix_items_order ON order_items(order_id);")
measure("v2 + indexes on foreign keys", v1)
measure("v3 + single joined query", v3)
assert all(json.loads(v1(c)) == json.loads(v3(c)) for c in sample[:10]), "results differ"
print("v1 and v3 return identical results")
```

```text
103,167 orders, 257,774 items
v1 original (N+1, no indexes)            p50    79.1 ms  p95   959.5 ms  queries/request   97.2
v2 + indexes on foreign keys             p50    21.6 ms  p95   253.4 ms  queries/request   97.2
v3 + single joined query                 p50     0.7 ms  p95     2.9 ms  queries/request    1.0
v1 and v3 return identical results
```

The first fix (indexes on the foreign keys) removes the full scans inside the loops; the second (one joined query) removes the round trips: 97 queries per request on average, and hundreds for customers with long histories, become one. With indexes alone, p95 is still above the 200 ms SLO; with both fixes it is a few milliseconds. Together they bring the p95 down by orders of magnitude, with identical output verified. Each step was guided by a measurement: traces showed the query count, query plans showed the scans.

## Further steps and verification

- **Paginate**: return the latest 20 orders with keyset pagination; customers with 120 orders don't need them all at once.
- **Cache** product names (they rarely change) if the join becomes a cost.
- **Load test** the endpoint at expected peak (lesson 2.3) to confirm the SLO holds under concurrency, and check database CPU dropped.
- **Guard** against regression: a test asserting the number of queries per request (a cheap, noise-free metric, lesson 5.1).
- **Report**: before/after percentiles, query counts, database CPU, and the changes.

## Common mistakes

- **Adding servers** instead of finding the N+1.
- **Optimising code paths** that the profile says don't matter.
- **Changing several things at once** without measuring each.
- **Forgetting to verify** identical results.
- **Testing only small customers**, missing the long-history tail.

## Try it

After the fix, a few very large business customers (10,000 orders) still see 3 s responses. What would you do?

Possible answer: those customers hit the tail: the endpoint still returns everything. Add pagination (keyset by created date and id) with a default page size, return summaries without line items in the list (load details on demand), add a composite index on `(customer_id, created DESC)` to serve the first page directly, and consider precomputed order totals. Then test specifically with the largest customers, since they define p99.

## Summary

- Start from the symptom and SLO, reproduce, measure (traces, query counts, plans), and fix the dominant costs first.
- Ordinary fixes (indexes, removing N+1 queries, pagination, caching) often give order-of-magnitude improvements.
- Verify results and performance, guard against regression, and test the tail (largest customers).

## Key terms

- **Trace span:** A timed operation within a request trace.
- **N+1 queries:** One query per item in a loop.
- **Foreign key index:** An index on a column referencing another table.
- **Regression guard:** A test that detects a performance property getting worse.
- **Tail customers:** Users with unusually large data driving high percentiles.
