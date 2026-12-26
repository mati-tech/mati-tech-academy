---
title: Injection flaws
module: 3
position: 2
minutes: 40
objectives:
  - Find and explain SQL injection
  - Recognise other injection types
  - Recommend the right fix
skills: [pentest-discovery-exploitation]
sources:
  - title: "OWASP: SQL injection prevention cheat sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
  - title: "PortSwigger Web Security Academy: SQL injection"
    url: https://portswigger.net/web-security/sql-injection
  - title: "OWASP: Cross-site scripting prevention cheat sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html
---

## Why this matters

Injection happens when user input is mixed into a command or query as **code** rather than **data**. It has been near the top of every vulnerability list for twenty years, because one mistake in one query can expose a whole database, and it still appears in new code, especially with string-built SQL, shell commands and templates. Testers must recognise it quickly and explain the fix so developers stop repeating it.

## Injection types

| Type | Interpreter | Typical impact |
|---|---|---|
| **SQL injection** | Database | Read or change all data, bypass logins |
| **Cross-site scripting (XSS)** | Victim's browser (HTML/JavaScript) | Steal sessions, act as the user |
| **OS command injection** | Shell | Run commands on the server |
| **Server-side template injection** | Template engine | Often code execution |
| **LDAP, XPath, NoSQL injection** | Directory or document stores | Data access, auth bypass |

The test idea is the same: send input containing the interpreter's special characters (`'`, `"`, `;`, `<`, `{{`) and watch for errors, changed behaviour or timing differences.

## SQL injection in a lab login

The example is a deliberately vulnerable login function from a lab app, using SQLite. It's tested with a normal login, a single quote (to provoke an error) and a classic always-true condition, then compared with the fixed version using parameters:

```python
import sqlite3, hashlib
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, pw_sha256 TEXT, role TEXT)")
for u, p, r in [("admin", "S3cure!Adm1n", "admin"), ("ana", "ana-pass-2026", "user")]:
    db.execute("INSERT INTO users (username, pw_sha256, role) VALUES (?,?,?)", (u, hashlib.sha256(p.encode()).hexdigest(), r))
h = lambda p: hashlib.sha256(p.encode()).hexdigest()

def login_vulnerable(user, pw):
    q = f"SELECT username, role FROM users WHERE username = '{user}' AND pw_sha256 = '{h(pw)}'"   # input pasted into SQL
    try: return db.execute(q).fetchone()
    except sqlite3.Error as e: return f"DB error: {e}"
def login_fixed(user, pw):
    return db.execute("SELECT username, role FROM users WHERE username = ? AND pw_sha256 = ?", (user, h(pw))).fetchone()

tests = [("ana", "ana-pass-2026"), ("ana", "wrong"), ("ana'", "x"), ("admin' --", "anything")]
for user, pw in tests:
    print(f"user={user!r:13} vulnerable -> {str(login_vulnerable(user, pw)):58} fixed -> {login_fixed(user, pw)}")
```

```text
user='ana'         vulnerable -> ('ana', 'user')                                            fixed -> ('ana', 'user')
user='ana'         vulnerable -> None                                                       fixed -> None
user="ana'"        vulnerable -> DB error: unrecognized token: "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881" fixed -> None
user="admin' --"   vulnerable -> ('admin', 'admin')                                         fixed -> None
```

The single quote breaks the query and leaks a database error, a strong hint of injection. `admin' --` closes the string and comments out the password check, logging in as admin without a password. The parameterised version treats the same input as plain data and rejects it. In tests, prove SQL injection with the least harmful technique that convinces (an error, a boolean difference, a version string), not by dumping customer tables. Tools like sqlmap automate detection, but use them carefully and within the rules of engagement, since they send many requests and can modify data.

## Fixes to recommend

- **Parameterised queries / prepared statements** everywhere (ORMs do this by default; watch for raw query helpers).
- **Allow-lists** for things that can't be parameters (sort columns, table names).
- **Least privilege** database accounts (the app account shouldn't be able to drop tables or read other schemas).
- For XSS: **context-aware output encoding** (templating engines with auto-escaping), a Content Security Policy.
- For commands: avoid the shell; pass argument lists (`subprocess.run([...])`).
- Don't show database errors to users; log them instead.

"Input filtering" alone (blocking quotes or keywords) is not a fix: it's usually bypassable and breaks legitimate input like the name O'Brien.

## Common mistakes

- **Recommending blacklists** instead of parameterisation.
- **Dumping real data** to prove the issue.
- **Missing second-order injection** (input stored, then used unsafely later).
- **Testing only GET parameters** and missing JSON bodies, headers and cookies.
- **Running automated injection tools** against production without agreement.

## Try it

A search page returns `Results for <b>bags</b>` when you search for `<b>bags</b>`, with "bags" in bold. What does that tell you, how would you confirm safely, and what fix do you recommend?

Possible answer: the input is reflected into the page without HTML encoding, so it's likely vulnerable to reflected XSS. Confirm with a harmless payload that shows execution without harming anyone, for example one that changes page text or calls `alert(document.domain)` in your own browser session only. Recommend context-aware output encoding (auto-escaping templates), plus a Content Security Policy and HttpOnly session cookies to reduce impact.

## Summary

- Injection mixes input into a command or query as code; SQL injection, XSS, command and template injection are the main types.
- Test with special characters and observe errors, behaviour and timing; prove impact with the least harmful technique.
- Recommend parameterised queries, output encoding, avoiding shells, least privilege and hidden errors, never blacklists alone.

## Key terms

- **SQL injection:** Changing a database query through crafted input.
- **Parameterised query:** A query with placeholders whose values are sent separately as data.
- **Cross-site scripting (XSS):** Injecting script into pages viewed by others.
- **Second-order injection:** Stored input that is later used unsafely.
- **Output encoding:** Converting characters so browsers treat them as text.
