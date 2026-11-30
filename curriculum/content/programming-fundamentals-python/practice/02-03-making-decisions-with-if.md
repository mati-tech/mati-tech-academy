---
title: Delivery price calculator
kind: homework
submit: [text, file]
points: 10
minutes: 30
---

## Task

A shop charges for delivery like this:

- Orders of **5,000 rubles or more**: free delivery.
- Orders under 5,000 rubles: **300 rubles** delivery inside the city, **600 rubles** outside the city.
- Customers with a **loyalty card** get delivery at **half price** (when it isn't already free).

Write `delivery.py` that asks:

1. the order total in rubles;
2. whether the address is in the city (`yes` or `no`);
3. whether the customer has a loyalty card (`yes` or `no`).

Then print the delivery price and the total to pay.

Make the yes/no questions forgiving: `Yes`, `YES` and ` yes ` should all count as yes. (Hint: `.strip().lower()`.)

Test your program with at least these three cases and include the output:

| Order total | In the city | Card | Expected delivery |
| --- | --- | --- | --- |
| 6200 | no | no | 0 |
| 1800 | yes | no | 300 |
| 1800 | no | yes | 300 |

## What to hand in

Your `delivery.py` and the output of the three test runs.

## How it's graded

| Criterion | Points |
| --- | --- |
| Free delivery rule correct | 2 |
| City and outside-city prices correct | 2 |
| Loyalty discount applied only when delivery isn't free | 3 |
| Yes/no answers handled case-insensitively | 2 |
| The three test runs included | 1 |
