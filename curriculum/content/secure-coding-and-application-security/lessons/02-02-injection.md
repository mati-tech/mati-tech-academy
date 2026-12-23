---
title: Injection
module: 2
position: 2
minutes: 35
objectives:
  - Prevent SQL injection with parameterised queries
  - Prevent OS command injection
  - Recognise other injection types
skills: [secure-coding-practices]
sources:
  - title: "OWASP SQL Injection Prevention Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
  - title: "OWASP OS Command Injection Defense Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html
  - title: "Python docs: sqlite3 placeholders"
    url: https://docs.python.org/3/library/sqlite3.html#sqlite3-placeholders
---

## Why this matters

**Injection** happens when untrusted data is mixed into a command or query and changes its meaning. SQL injection has been exploited for over 25 years and is still found regularly, because one string concatenation is enough. The fix is simple and reliable: keep data and code separate.

## SQL injection

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE users(id INTEGER PRIMARY KEY, email TEXT, role TEXT, password_hash TEXT);
INSERT INTO users(email, role, password_hash) VALUES
 ('anna@example.com', 'student', 'scrypt$...a1'), ('ivan@example.com', 'student', 'scrypt$...b2'),
 ('admin@example.com', 'admin', 'scrypt$...c3');
""")

def find_user_vulnerable(email):
    sql = f"SELECT id, email, role FROM users WHERE email = '{email}'"      # string building
    return sql, db.execute(sql).fetchall()

def find_user(email):
    return db.execute("SELECT id, email, role FROM users WHERE email = ?", (email,)).fetchall()

for attempt in ["anna@example.com", "x' OR '1'='1", "x' UNION SELECT id, email, password_hash FROM users --"]:
    sql, rows = find_user_vulnerable(attempt)
    print("vulnerable:", sql)
    print("   rows:", rows)
    print("parameterised rows:", find_user(attempt))
```

```text
vulnerable: SELECT id, email, role FROM users WHERE email = 'anna@example.com'
   rows: [(1, 'anna@example.com', 'student')]
parameterised rows: [(1, 'anna@example.com', 'student')]
vulnerable: SELECT id, email, role FROM users WHERE email = 'x' OR '1'='1'
   rows: [(1, 'anna@example.com', 'student'), (2, 'ivan@example.com', 'student'), (3, 'admin@example.com', 'admin')]
parameterised rows: []
vulnerable: SELECT id, email, role FROM users WHERE email = 'x' UNION SELECT id, email, password_hash FROM users --'
   rows: [(1, 'anna@example.com', 'scrypt$...a1'), (2, 'ivan@example.com', 'scrypt$...b2'), (3, 'admin@example.com', 'scrypt$...c3')]
parameterised rows: []
```

With concatenation, `' OR '1'='1` returns every user and the `UNION` payload pulls password hashes into the result. With a **placeholder** (`?`, `%s` or `:name` depending on the driver), the database receives the query structure and the data separately: the payload is just an email address that doesn't exist.

Rules:

- **Always use parameterised queries** (prepared statements) or a safe query builder or ORM.
- Placeholders work for **values**, not identifiers: for dynamic column names or sort orders, map user choices through an **allow-list** (`{"date": "created_at", "price": "price"}`).
- Be careful with ORM **raw SQL** features (`raw()`, `text()`, `execute()` with f-strings): they bring the risk back.
- Defence in depth: least-privilege database accounts, no detailed SQL errors to users, monitoring.

## OS command injection

```python
import subprocess

def ping_vulnerable(host):
    return subprocess.run(f"echo pinging {host}", shell=True, capture_output=True, text=True).stdout

def ping_safe(host):
    import re
    if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", host):
        raise ValueError("invalid host name")
    return subprocess.run(["echo", "pinging", host], capture_output=True, text=True).stdout   # no shell

payload = "example.com; echo INJECTED: $(id -un)"
print("vulnerable:", ping_vulnerable(payload).strip())
print("argument list:", subprocess.run(["echo", "pinging", payload], capture_output=True, text=True).stdout.strip())
try:
    ping_safe(payload)
except ValueError as e:
    print("validated:", e)
```

```text
vulnerable: pinging example.com
INJECTED: root
argument list: pinging example.com; echo INJECTED: $(id -un)
validated: invalid host name
```

(`echo` stands in for a real `ping` so the example is harmless.) With `shell=True`, the shell interprets `;` and `$(...)`, running the attacker's command. Passing an **argument list without a shell** means the payload is one literal argument. Best of all, avoid external commands entirely and use a library (a Python ping library, `shutil` for file operations, image libraries instead of calling ImageMagick through the shell).

## Other injection types

| Type | Where | Defence |
|---|---|---|
| NoSQL injection | MongoDB queries built from JSON input (`{"$ne": null}`) | Validate types, use query builders, disallow operators in input |
| LDAP injection | Directory searches | Escape special characters, use frameworks |
| Template injection (SSTI) | User input rendered as a template (`render_template_string(user_input)`) | Never treat input as a template |
| Header injection | CR/LF in headers (`\r\n` → response splitting) | Reject control characters; framework header APIs |
| Log injection | Newlines in logged input create fake log entries | Encode newlines; structured (JSON) logging |
| XPath, XML (XXE) | XML parsers resolving external entities | Disable DTDs and external entities (defusedxml) |
| LLM prompt injection | Untrusted text instructs a language model | Treat model output as untrusted, limit tool permissions |

## Common mistakes

- **Escaping quotes by hand** instead of parameterising.
- **Parameterising values but concatenating identifiers** (`ORDER BY {sort}`).
- **`shell=True` or `os.system` with user input.**
- **Assuming input from "internal" services or databases is safe** (second-order injection).
- **Detailed database errors** returned to users.

## Try it

A product search endpoint accepts `q` (search text), `sort` (one of name, price, date) and `dir` (asc or desc). Write the safe query construction in Python with sqlite3.

Possible answer: `SORTS = {"name": "name", "price": "price", "date": "created_at"}`; `col = SORTS.get(sort)` and `d = "DESC" if dir == "desc" else "ASC"`, rejecting unknown sorts with a 400; then `db.execute(f"SELECT id, name, price FROM products WHERE name LIKE ? ORDER BY {col} {d} LIMIT 50", (f"%{q}%",))`. The identifiers come only from the allow-list; the search text goes through a placeholder (escape `%` and `_` inside `q` if they shouldn't act as wildcards).

## Summary

- Injection mixes untrusted data into commands; keep data separate from code.
- Use parameterised queries for SQL and allow-lists for identifiers; avoid the shell and pass argument lists.
- The same principle applies to NoSQL, LDAP, templates, headers, logs, XML and LLM prompts.

## Key terms

- **Injection:** Untrusted data altering the meaning of a command or query.
- **SQL injection:** Injection into database queries.
- **Parameterised query:** A query with placeholders bound to data separately.
- **Command injection:** Injection into operating-system commands.
- **Second-order injection:** Injection via data stored earlier and used later.
- **SSTI:** Server-side template injection.
