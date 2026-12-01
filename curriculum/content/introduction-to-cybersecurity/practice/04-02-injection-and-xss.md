---
title: Find and fix the flaws in a notes app
kind: lab
submit: [file, text]
points: 20
minutes: 90
---

## Task

Below is the core of a small notes app, written quickly and badly. It contains **at least eight** security flaws from this module and earlier ones. Save it as `vuln_app.py` and run it: the last four lines already show some of the problems.

```python
import hashlib
import sqlite3
import subprocess

ADMIN_API_KEY = "sk_live_51HxQ2demo-not-real-key"

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, password TEXT, role TEXT)")
conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, owner_id INTEGER, text TEXT)")

def register(name, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    conn.execute(f"INSERT INTO users (name, password, role) VALUES ('{name}', '{hashed}', 'user')")

def login(name, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    row = conn.execute(
        f"SELECT id, role FROM users WHERE name = '{name}' AND password = '{hashed}'"
    ).fetchone()
    return row

def add_note(user_id, text):
    conn.execute("INSERT INTO notes (owner_id, text) VALUES (?, ?)", (user_id, text))

def show_note(user_id, note_id):
    row = conn.execute("SELECT text FROM notes WHERE id = ?", (note_id,)).fetchone()
    return f"<div class='note'>{row[0]}</div>"

def export_note(note_id, filename):
    subprocess.run(f"echo exporting note {note_id} > {filename}", shell=True)

def is_admin(user):
    try:
        return user[1] == "admin"
    except Exception:
        return True

register("anna", "correct horse battery staple")
register("ben", "another long passphrase here")
add_note(1, "Anna's private note")
add_note(2, "<script>alert('XSS')</script>")
print(login("anna", "correct horse battery staple"))
print(show_note(2, 1))
print(show_note(1, 2))
print(is_admin(None))
```

1. **Find the flaws.** Make a table with one row per flaw: the line or function, what's wrong, which OWASP Top 10:2025 category it belongs to, and what an attacker could do with it.
2. **Fix them all** in a new file, `fixed_app.py`, keeping the same functions. Use what you've learned: parameterized SQL, a proper password hash (lesson 2.3), a server-side ownership check in `show_note`, output encoding, no shell, fail-safe error handling and no secrets in code.
3. **Prove it.** Add a few lines at the end of `fixed_app.py` that show each attack failing: for example, `show_note(2, 1)` must refuse, a name like `x', 'y', 'admin') --` must not create an admin, the XSS note must come out encoded, and `is_admin(None)` must be `False`.

## What to hand in

Your flaw table, `fixed_app.py`, and the output of running it.

## How it's graded

| Criterion | Points |
| --- | --- |
| At least eight flaws found, each with a correct OWASP category | 6 |
| SQL injection and password storage fixed correctly | 4 |
| Access control, XSS and command injection fixed correctly | 5 |
| Secret removed from code and error handling fails safe | 3 |
| Demonstration shows each attack failing | 2 |
