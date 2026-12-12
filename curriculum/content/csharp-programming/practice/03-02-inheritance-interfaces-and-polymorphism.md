---
title: Model a notification system
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Design a small library (class library project) for sending notifications:

1. An `INotificationChannel` interface with `Task SendAsync(Notification n)` and a `Name` property; implementations for console, file (append to a log) and a "fake SMS" that fails randomly.
2. `Notification` as a record with recipient, subject, body and a `Priority` enum.
3. A `Notifier` class that receives channels through its constructor, sends each notification to all channels appropriate for its priority (switch expression), and returns a summary record of successes and failures (catching channel exceptions).
4. An abstract base class where it really helps (for example shared formatting), and an explanation of why other parts use interfaces or composition instead.
5. Enable nullable reference types with zero warnings.

## What to hand in

A link to the repository and a text answer with a sample run and your design explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clean interfaces and implementations | 6 |
| Records, enums and switch expressions used well | 4 |
| Robust error handling and summary | 4 |
| Justified use of inheritance vs composition | 4 |
| No nullable warnings | 2 |
