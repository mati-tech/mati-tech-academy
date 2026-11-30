---
title: Tuples, sets and choosing a structure
module: 5
position: 3
minutes: 25
objectives:
  - Use tuples for fixed groups of values and unpack them
  - Use sets to remove duplicates and test membership
  - Choose between a list, dictionary, tuple and set for a task
skills: [python-data-structures]
sources:
  - title: "The Python Tutorial: Tuples and Sequences"
    url: https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences
  - title: "The Python Tutorial: Sets"
    url: https://docs.python.org/3/tutorial/datastructures.html#sets
---

## Why this matters

Lists and dictionaries handle most jobs, but Python has two more structures that make some problems much simpler. **Tuples** protect data that shouldn't change, and **sets** remove duplicates and answer "is this in here?" very quickly. Choosing the right structure often makes the rest of the code almost write itself.

## Tuples: fixed groups of values

A **tuple** is like a list that can't be changed. Write it with round brackets:

```python
point = (3, 5)
date = (2026, 12, 1)
rgb_red = (255, 0, 0)
print(point[0], date[1])   # 3 12
```

Indexing and slicing work as with lists, but changing an item doesn't:

```python
>>> point = (3, 5)
>>> point[0] = 10
Traceback (most recent call last):
  ...
TypeError: 'tuple' object does not support item assignment
```

Being unchangeable (**immutable**) is useful: a tuple is a promise that this group of values stays together as it is. Tuples are a natural fit for coordinates, dates, colours, or a row from a table.

### Unpacking

You can split a tuple into separate variables in one line:

```python
point = (3, 5)
x, y = point
print(x, y)   # 3 5
```

This is how a function can return several values: it returns a tuple, and the caller unpacks it.

```python
def min_max(numbers):
    return min(numbers), max(numbers)

low, high = min_max([7, 2, 9, 4])
print(f"Lowest {low}, highest {high}")
```

Output: `Lowest 2, highest 9`

You've already used unpacking in `for item, price in prices.items():`, where each pair is a tuple.

## Sets: unique items

A **set** is an unordered collection with **no duplicates**. Write it with curly brackets (without `key:` pairs), or turn a list into a set with `set()`:

```python
>>> visitors = ["anna", "ivan", "anna", "olga", "ivan"]
>>> unique = set(visitors)
>>> len(unique)
3
>>> "olga" in unique
True
```

Two things to remember:

- A set has **no order**, so the items may print in any order, and you can't use indexes like `unique[0]`.
- An empty set is written `set()`. `{}` is an empty **dictionary**.

Add items with `.add()` and remove them with `.discard()`:

```python
tags = {"python", "beginner"}
tags.add("loops")
tags.add("python")       # already there, nothing changes
tags.discard("beginner")
print(sorted(tags))      # ['loops', 'python']
```

### Set operations

Sets can be compared like circles in a diagram:

```python
>>> monday = {"anna", "ivan", "olga"}
>>> tuesday = {"ivan", "olga", "petr"}
>>> sorted(monday & tuesday)
['ivan', 'olga']
>>> sorted(monday | tuesday)
['anna', 'ivan', 'olga', 'petr']
>>> sorted(monday - tuesday)
['anna']
```

- `a & b`, the **intersection**: items in both sets
- `a | b`, the **union**: items in either set
- `a - b`, the **difference**: items in `a` but not in `b`

(`sorted()` is used here only to print the results in a fixed order.)

> [!TIP]
> Checking `x in some_set` stays fast even with millions of items, while `x in some_list` has to look at the items one by one. If you check membership a lot, use a set.

## Choosing a structure

| Use a… | When you need… | Example |
| --- | --- | --- |
| **list** `[ ]` | an ordered sequence that changes; duplicates allowed | shopping cart, scores in order, lines of a file |
| **dictionary** `{k: v}` | to look things up by a name or ID | phone book, prices by product, word counts |
| **tuple** `( )` | a small fixed group of values that belong together | coordinates, a date, a returned pair |
| **set** `{ }` | unique items and fast "is it in here?" checks | unique visitors, tags, words already seen |

Structures combine: a **list of dictionaries** for records (contacts), a **dictionary of lists** for groups (students per class), a **set** of seen IDs to skip duplicates.

## Example: one task, the right tools

Students and the courses they've finished:

```python
finished = {
    "anna": ["python", "web", "sql"],
    "ivan": ["python", "linux"],
    "olga": ["web", "python", "linux"],
}

all_courses = set()
for courses in finished.values():
    all_courses.update(courses)        # add every item of the list
print(f"Courses finished by anyone: {sorted(all_courses)}")

everyone = set(finished["anna"]) & set(finished["ivan"]) & set(finished["olga"])
print(f"Finished by everyone: {sorted(everyone)}")

for name, courses in finished.items():
    print(f"{name}: {len(courses)} courses")
```

```text
Courses finished by anyone: ['linux', 'python', 'sql', 'web']
Finished by everyone: ['python']
anna: 3 courses
ivan: 2 courses
olga: 3 courses
```

A dictionary maps each student to a list, and sets answer the "anyone" and "everyone" questions in a line each.

## Try it

1. Write a function that returns a tuple `(count, total, average)` for a list of numbers, and unpack the result.
2. Given two lists of email addresses, print the addresses that appear in both, using sets.
3. For each task, say which structure you'd use: a playlist; the number of seats left on each flight; the GPS position of a shop; the countries a user has visited.

Suggested answers for 3: list; dictionary; tuple; set.

## Summary

- Tuples are immutable sequences: `(3, 5)`. Unpack them with `x, y = point`.
- Functions return several values as a tuple.
- Sets hold unique items with no order; use `set()` for an empty set.
- `&`, `|` and `-` give the intersection, union and difference of sets.
- Lists for ordered sequences, dictionaries for lookups by key, tuples for fixed groups, sets for unique items.

## Key terms

- **Tuple:** An ordered collection that can't be changed.
- **Immutable:** Can't be changed after it's created.
- **Unpacking:** Assigning the items of a tuple or list to several variables at once.
- **Set:** An unordered collection with no duplicate items.
- **Intersection:** The items two sets have in common.
