---
title: Secure password storage and login
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Build a small login module in Python (or another language):

1. Register users with a password policy matching NIST SP 800-63B-4: minimum length, a blocklist of at least 100 common passwords, no composition rules.
2. Store passwords with Argon2id, scrypt or bcrypt, keeping the algorithm and parameters with each hash.
3. Verify with a constant-time comparison, and **rehash** on login when the stored parameters are weaker than the current ones.
4. Add rate limiting per account and per IP that slows down repeated failures without permanent lockout.
5. Write tests for each feature.

## What to hand in

A link to the code and a text answer with test output and a short explanation of your parameter choices.

## How it's graded

| Criterion | Points |
| --- | --- |
| Policy and blocklist | 3 |
| Correct slow, salted hashing with stored parameters | 5 |
| Rehash on login | 3 |
| Rate limiting and tests | 4 |
