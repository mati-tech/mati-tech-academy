---
title: Lists
module: 5
position: 1
minutes: 25
objectives:
  - Create lists and read items by index, including negative indexes
  - Take slices of a list
  - Add, change, remove and sort items
  - Loop over a list and build a new list
skills: [python-data-structures]
sources:
  - title: "The Python Tutorial: Lists (introduction)"
    url: https://docs.python.org/3/tutorial/introduction.html#lists
  - title: "The Python Tutorial: More on Lists"
    url: https://docs.python.org/3/tutorial/datastructures.html#more-on-lists
---

## Why this matters

Real programs rarely deal with one value at a time: a shopping cart has many items, a class has many students, a playlist has many songs. A **list** keeps many values in order under one name, and it's the data structure you'll use most in Python.

## Creating a list

Put items in square brackets, separated by commas:

```python
fruits = ["apple", "banana", "cherry"]
scores = [78, 92, 65]
empty = []
mixed = ["Anna", 21, True]
print(len(fruits))   # 3
```

Lists can hold any type, even other lists, but usually all items have the same type.

## Indexing: getting one item

Each item has a position number, its **index**. **Counting starts at 0**:

| Index | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Item | `"apple"` | `"banana"` | `"cherry"` |
| Negative index | -3 | -2 | -1 |

```python
>>> fruits = ["apple", "banana", "cherry"]
>>> fruits[0]
'apple'
>>> fruits[2]
'cherry'
>>> fruits[-1]
'cherry'
```

Negative indexes count from the end: `-1` is the last item, `-2` the one before it.

Asking for an index that doesn't exist raises an error:

```python
>>> fruits = ["apple", "banana", "cherry"]
>>> fruits[3]
Traceback (most recent call last):
  ...
IndexError: list index out of range
```

With 3 items, the last index is 2, not 3. This off-by-one mistake is very common.

## Slicing: getting several items

`list[start:stop]` gives a new list from `start` up to, but not including, `stop`, like `range()`:

```python
>>> nums = [10, 20, 30, 40, 50]
>>> nums[1:3]
[20, 30]
>>> nums[:2]
[10, 20]
>>> nums[2:]
[30, 40, 50]
>>> nums[-2:]
[40, 50]
```

Leaving out `start` means "from the beginning"; leaving out `stop` means "to the end". Slicing works on strings too: `"Python"[0:3]` is `"Pyt"`.

## Changing a list

Lists are **mutable**: you can change them after creating them.

```python
cart = ["bread", "milk"]
cart.append("eggs")          # add to the end
cart.insert(0, "coffee")     # add at index 0
cart[1] = "rye bread"        # replace an item
print(cart)

cart.remove("milk")          # remove by value (the first match)
last = cart.pop()            # remove and return the last item
print(cart, last)
```

```text
['coffee', 'rye bread', 'milk', 'eggs']
['coffee', 'rye bread'] eggs
```

| Method | What it does |
| --- | --- |
| `append(x)` | Add `x` at the end |
| `insert(i, x)` | Add `x` at index `i` |
| `remove(x)` | Remove the first item equal to `x` (error if missing) |
| `pop()` / `pop(i)` | Remove and return the last item / item `i` |
| `sort()` | Sort the list in place |
| `reverse()` | Reverse the list in place |
| `count(x)` | How many times `x` appears |
| `index(x)` | The index of the first `x` |

### Sorting

```python
>>> scores = [78, 92, 65, 88]
>>> sorted(scores)
[65, 78, 88, 92]
>>> scores
[78, 92, 65, 88]
>>> scores.sort(reverse=True)
>>> scores
[92, 88, 78, 65]
```

`sorted(list)` returns a **new** sorted list and leaves the original alone. `list.sort()` changes the list itself and returns `None`, so don't write `scores = scores.sort()`.

## Looping and building new lists

Use a `for` loop to go through a list, and `append` to build a new one:

```python
prices = [120, 45, 300, 80]
with_vat = []
for p in prices:
    with_vat.append(p * 1.2)
print(with_vat)
```

Output: `[144.0, 54.0, 360.0, 96.0]`

When you need the index as well as the item, use `enumerate()`:

```python
tasks = ["write report", "call Ivan", "buy tickets"]
for number, task in enumerate(tasks, start=1):
    print(f"{number}. {task}")
```

```text
1. write report
2. call Ivan
3. buy tickets
```

> [!TIP]
> Python has a compact way to build a list from a loop, called a **list comprehension**: `with_vat = [p * 1.2 for p in prices]`. It does the same as the loop above. Use whichever you find clearer.

## Example: a to-do list

```python
todo = []
while True:
    item = input("Add a task (Enter to finish): ").strip()
    if item == "":
        break
    todo.append(item)

print(f"You have {len(todo)} tasks:")
for number, task in enumerate(todo, start=1):
    print(f"{number}. {task}")
```

## Try it

Given `marks = [4, 5, 3, 5, 2, 4, 5]`:

1. Print the first and last mark using indexes.
2. Print the first three marks with a slice.
3. Count how many 5s there are with a list method.
4. Build a new list containing only the marks of 4 or more, and print it.

Answers: 4 and 5; `[4, 5, 3]`; 3; `[4, 5, 5, 4, 5]`.

## Summary

- A list keeps items in order: `["a", "b", "c"]`.
- Indexes start at 0; `-1` is the last item; a missing index raises `IndexError`.
- Slices `list[start:stop]` stop before `stop`.
- `append`, `insert`, `remove`, `pop` and `sort` change the list; `sorted()` returns a new one.
- Loop with `for`, and use `enumerate()` when you need positions.

## Key terms

- **List:** An ordered, changeable collection of items.
- **Index:** The position of an item, starting from 0.
- **Slice:** A part of a list or string, written `[start:stop]`.
- **Mutable:** Can be changed after it's created.
- **IndexError:** The error raised when an index is outside the list.
