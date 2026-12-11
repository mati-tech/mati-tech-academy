---
title: Test without typing or the internet
kind: homework
submit: text
points: 15
minutes: 45
---

## Task

Here is a small weather-alert program:

```python
import json
import urllib.request


def fetch_temperature(city):
    url = f"https://weather.example.com/now?city={city}"
    with urllib.request.urlopen(url, timeout=5) as response:
        return json.load(response)["temp_c"]


def alert_for(temp_c):
    if temp_c <= -20:
        return "Extreme cold: stay indoors"
    if temp_c >= 35:
        return "Heat warning: drink water"
    return None


def main(notifier):
    city = input("City: ").strip()
    if not city:
        print("No city given")
        return
    message = alert_for(fetch_temperature(city))
    if message:
        notifier.send(city, message)
        print(f"Alert sent for {city}")
    else:
        print(f"No alert for {city}")
```

Save it as `weather.py`. Write `test_weather.py` with:

1. A parametrized test of `alert_for` using boundary values (lesson 3.1) for both limits. It needs no doubles at all.
2. A test of `main` where the user types `Yakutsk`, `fetch_temperature` returns −40, and a `Mock` notifier is passed in. Check that `notifier.send` was called once with the right arguments, and that the printed output is `Alert sent for Yakutsk`.
3. A test where the temperature is 20: check that `notifier.send` was **not** called (look up `assert_not_called` in the `unittest.mock` documentation) and what was printed.
4. A test where the user types only spaces: check the output, and that `fetch_temperature` was never called (hint: replace it with a `Mock` too).

None of your tests may use the network or wait for typing.

## What to hand in

Your `test_weather.py` and the `pytest -v` output, as text, plus one sentence explaining why `main` was easy to test with a mock notifier.

## How it's graded

| Criterion | Points |
| --- | --- |
| Boundary tests for both limits (−21/−20/−19 or −20/−19, and 34/35) | 3 |
| `input` and `fetch_temperature` replaced with `monkeypatch`, in the right module | 4 |
| Mock notifier checked with `assert_called_once_with` and `assert_not_called` | 4 |
| Printed output checked with `capsys` | 2 |
| All tests pass with no network access; sensible explanation of dependency injection | 2 |
