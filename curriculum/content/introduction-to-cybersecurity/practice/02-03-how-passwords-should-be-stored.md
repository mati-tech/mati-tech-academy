---
title: Build a safe sign-up and login
kind: lab
submit: [file, text]
points: 20
minutes: 90
---

## Task

Write a small Python program, `accounts.py`, that stores user accounts in an SQLite database (the SQL course's lesson on using a database from Python shows how) and follows everything from this module.

1. **Sign-up:** `register(conn, email, password)`:
   - rejects passwords shorter than 15 characters, and longer than 64;
   - rejects passwords found in a blocklist file `common-passwords.txt` (create one with at least 20 common passwords, such as `123456789012345` and `passwordpassword`), comparing the **whole** password, ignoring case;
   - does **not** require capitals, digits or symbols;
   - stores the email and a salted scrypt (or Argon2id, with `argon2-cffi`) hash with its settings, never the password;
   - uses placeholders in every SQL statement.
2. **Login:** `login(conn, email, password)` returns `True` or `False`, comparing hashes in constant time. It must give the **same** answer and message whether the email doesn't exist or the password is wrong.
3. **Slow down guessing:** after 5 failed logins for an email, refuse further attempts for that email for 15 minutes (store the count and time in the database).
4. **Test it:** write a short script that shows: a successful sign-up; a rejected short password; a rejected blocklisted password; a duplicate email; a successful login; a failed login; and the lockout after 5 failures.
5. **Inspect:** open the database and show that no password appears in it.

## What to hand in

`accounts.py`, your test script and its output, a screenshot or printout of the users table, and three sentences explaining why the login gives the same message for an unknown email and a wrong password.

## How it's graded

| Criterion | Points |
| --- | --- |
| Length and blocklist rules correct, no composition rules | 4 |
| Salted slow hash stored with settings; no plain-text passwords anywhere | 5 |
| Parameterized SQL everywhere | 3 |
| Constant-time check and identical messages for unknown email and wrong password | 3 |
| Working lockout after 5 failures | 3 |
| Test output covers every case | 2 |
