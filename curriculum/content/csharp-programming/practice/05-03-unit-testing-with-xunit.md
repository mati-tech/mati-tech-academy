---
title: Test a booking rules library
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Create a solution with a class library and an xUnit test project for a room booking service:

1. Rules: bookings are 30 minutes to 4 hours, start on the hour or half hour, can't overlap existing bookings for the same room, and can't be in the past.
2. Inject an `IBookingRepository` and a `TimeProvider` so tests control data and time.
3. Write tests with `[Fact]` and `[Theory]` covering every rule, including boundaries (exactly 30 minutes, exactly 4 hours, back-to-back bookings).
4. Use a hand-written fake or NSubstitute for the repository and verify that valid bookings are saved and invalid ones aren't.
5. Run `dotnet test` with coverage and report the result.

## What to hand in

A link to the repository and a text answer with test output and coverage summary.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct implementation of the rules | 3 |
| Testable design with injected dependencies | 3 |
| Thorough tests including boundaries | 6 |
| Coverage report and reflection | 3 |
