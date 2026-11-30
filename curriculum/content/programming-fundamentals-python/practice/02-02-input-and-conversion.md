---
title: Trip cost calculator
kind: homework
submit: [text, file]
points: 10
minutes: 30
---

## Task

Write `trip.py` that asks the user for:

1. the distance of a trip in kilometres (decimals allowed);
2. the car's fuel use in litres per 100 km (decimals allowed);
3. the price of one litre of fuel in rubles (decimals allowed);
4. the number of people sharing the cost (a whole number).

Then print, each with 2 decimal places:

- the litres of fuel needed (distance × fuel use ÷ 100);
- the total fuel cost;
- the cost per person.

Example run:

```text
Distance (km): 420
Fuel use (litres per 100 km): 7.5
Fuel price (rubles per litre): 62.40
People sharing: 3
Fuel needed: 31.50 litres
Total cost: 1965.60 rubles
Per person: 655.20 rubles
```

## What to hand in

Your `trip.py` file (or its code as text) and the output of one run with your own numbers.

## How it's graded

| Criterion | Points |
| --- | --- |
| Reads all four values and converts them to the right types | 3 |
| Calculations are correct | 4 |
| Output uses f-strings with 2 decimal places | 2 |
| Clear variable names and at least one comment | 1 |
