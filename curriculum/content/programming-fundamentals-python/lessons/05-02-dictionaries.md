---
title: Dictionaries
module: 5
position: 2
minutes: 25
objectives:
  - Store key-value pairs in a dictionary
  - Look up, add, change and delete entries safely
  - Loop over keys, values and items
  - Count things with a dictionary
skills: [python-data-structures]
sources:
  - title: "The Python Tutorial: Dictionaries"
    url: https://docs.python.org/3/tutorial/datastructures.html#dictionaries
  - title: "Python docs: Mapping types (dict)"
    url: https://docs.python.org/3/library/stdtypes.html#mapping-types-dict
---

## Why this matters

A list finds things by position: "give me item 3". But often you want to find things by **name**: the phone number for "Anna", the price of "coffee", the capital of "France". A **dictionary** stores pairs of **keys** and **values**, so you can look up a value by its key instantly. Dictionaries are everywhere in real programs, and the data that websites and apps exchange (JSON) looks almost exactly like them.

## Creating a dictionary

Use curly brackets, with `key: value` pairs separated by commas:

```python
prices = {"coffee": 180, "tea": 120, "croissant": 150}
student = {"name": "Anna", "age": 21, "city": "Moscow"}
empty = {}
print(len(prices))   # 3 pairs
```

Keys are usually strings or numbers, and **each key appears only once**. Values can be anything: numbers, strings, lists, even other dictionaries.

## Looking up values

```python
>>> prices = {"coffee": 180, "tea": 120, "croissant": 150}
>>> prices["coffee"]
180
>>> prices["juice"]
Traceback (most recent call last):
  ...
KeyError: 'juice'
```

Looking up a missing key with square brackets raises a `KeyError`. Two safe ways to avoid it:

```python
>>> prices = {"coffee": 180, "tea": 120, "croissant": 150}
>>> "juice" in prices
False
>>> prices.get("juice")
>>> prices.get("juice", 0)
0
```

`in` checks whether a **key** exists. `.get(key, default)` returns the value, or the default (or `None`) if the key is missing.

## Adding, changing and deleting

```python
prices = {"coffee": 180, "tea": 120}
prices["juice"] = 200       # add a new pair
prices["coffee"] = 190      # change an existing value
del prices["tea"]           # delete a pair
print(prices)
```

Output: `{'coffee': 190, 'juice': 200}`

Assigning to a key adds it if it's new, or replaces the value if it already exists.

## Looping over a dictionary

```python
prices = {"coffee": 180, "tea": 120, "croissant": 150}

for item in prices:                    # keys
    print(item)

for price in prices.values():          # values
    print(price)

for item, price in prices.items():     # key and value together
    print(f"{item}: {price} rubles")
```

`.items()` is the one you'll use most. Dictionaries keep the order in which pairs were added.

## Counting with a dictionary

A very common job: count how often each thing appears. Use the thing as the key and the count as the value:

```python
text = "the cat and the dog and the bird"
counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1
print(counts)
```

Output: `{'the': 3, 'cat': 1, 'and': 2, 'dog': 1, 'bird': 1}`

`text.split()` breaks the text into a list of words. For each word, `counts.get(word, 0)` gives the current count (0 the first time), and we store it plus one.

To find the most common word, use `max()` with `key=counts.get`, which compares the keys by their values:

```python
counts = {"the": 3, "cat": 1, "and": 2}
top = max(counts, key=counts.get)
print(top, counts[top])   # the 3
```

## Lists of dictionaries

Records with several fields, such as contacts or products, are often stored as a list of dictionaries:

```python
contacts = [
    {"name": "Anna", "phone": "+7 900 111-22-33"},
    {"name": "Ivan", "phone": "+7 900 444-55-66"},
]
for c in contacts:
    print(f"{c['name']}: {c['phone']}")
```

Note the single quotes inside the f-string: the f-string itself uses double quotes.

## Example: a price list with a shopping total

```python
prices = {"coffee": 180, "tea": 120, "croissant": 150}
order = ["coffee", "croissant", "coffee", "juice"]

total = 0
for item in order:
    if item in prices:
        total += prices[item]
    else:
        print(f"Sorry, we don't sell {item}.")
print(f"Total: {total} rubles")
```

```text
Sorry, we don't sell juice.
Total: 510 rubles
```

## Try it

1. Make a dictionary of three countries and their capitals. Print the capital of one of them.
2. Add a fourth country, then loop over the dictionary and print `The capital of X is Y` for each.
3. Count the letters in `"mississippi"` with a dictionary.

Answer for 3: `{'m': 1, 'i': 4, 's': 4, 'p': 2}`.

## Summary

- A dictionary maps keys to values: `{"tea": 120}`.
- `d[key]` looks up a value and raises `KeyError` if the key is missing; `key in d` and `d.get(key, default)` are safe.
- `d[key] = value` adds or changes a pair; `del d[key]` removes it.
- Loop with `.items()` to get keys and values together.
- `counts[x] = counts.get(x, 0) + 1` is the classic counting pattern.

## Key terms

- **Dictionary:** A collection of key-value pairs, looked up by key.
- **Key:** The name used to find a value in a dictionary; each key is unique.
- **Value:** The data stored under a key.
- **KeyError:** The error raised when looking up a key that doesn't exist.
