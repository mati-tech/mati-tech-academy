---
title: A bank account class
kind: homework
submit: [link, text]
points: 15
minutes: 90
---

## Task

Design a `BankAccount` class with an owner, a balance stored in whole kopecks or cents (`std::int64_t`), and a transaction history. Provide `deposit`, `withdraw` (refuse overdrafts), `balance` and `history`. Keep the class invariant (balance never negative, amounts positive) private and enforced by the member functions.

Then write a small RAII class `ScopedTimer` that prints how long a scope took when it's destroyed (use `std::chrono::steady_clock`), and use it around a loop of 10 000 deposits.

## What to hand in

A link to the code and a text answer explaining your invariant, why money is stored as integers, and the output of a short demo.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, encapsulated BankAccount | 6 |
| Invariant enforced, errors reported clearly | 4 |
| Working RAII ScopedTimer | 3 |
| Explanation | 2 |
