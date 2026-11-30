---
title: Scope and modules
module: 4
position: 2
minutes: 25
objectives:
  - Explain local and global scope
  - Pass values in and out of functions instead of using global variables
  - Import and use modules from Python's standard library
  - Split your own code into modules
skills: [python-functions]
sources:
  - title: "The Python Tutorial: Modules"
    url: https://docs.python.org/3/tutorial/modules.html
  - title: "The Python Tutorial: Python Scopes and Namespaces"
    url: https://docs.python.org/3/tutorial/classes.html#python-scopes-and-namespaces
  - title: "Python docs: The Python Standard Library"
    url: https://docs.python.org/3/library/index.html
---

## Why this matters

Two questions come up as soon as you write functions: "Why can't I see this variable from over there?" and "Do I have to write everything myself?" The first is about **scope**: where a name is visible. The second is about **modules**: Python comes with a huge library of ready-made code, and you can split your own programs into files too.

## Local and global scope

A variable created **inside** a function is **local**: it exists only while the function runs, and only inside it.

```python
def make_greeting():
    message = "Hello!"     # local variable
    return message

print(make_greeting())
print(message)             # NameError: message only exists inside the function
```

The second `print` fails with `NameError: name 'message' is not defined`.

A variable created **outside** all functions is **global**. A function can **read** a global variable:

```python
discount = 15   # global

def final_price(price):
    return price * (100 - discount) / 100

print(final_price(2000))   # 1700.0
```

But **assigning** to a name inside a function creates a new local variable with that name; it doesn't change the global one:

```python
counter = 0

def add_one():
    counter = 1        # a new local variable, not the global one

add_one()
print(counter)         # still 0
```

> [!TIP]
> Python has a `global` statement that lets a function change a global variable, but it makes programs hard to follow and test. The better habit: **pass values in as parameters and send results out with return.**

```python
def add_one(counter):
    return counter + 1

counter = 0
counter = add_one(counter)
print(counter)         # 1
```

## Modules: code you can import

A **module** is a file of Python code you can use in your program. Python ships with hundreds of them, called the **standard library**. Load one with `import`:

```python
import math

print(math.sqrt(16))       # 4.0
print(math.pi)             # 3.141592653589793
print(math.ceil(4.2))      # 5, round up
```

You write the module name, a dot, and the name of what you want from it. A few useful standard modules:

| Module | Useful for | Example |
| --- | --- | --- |
| `math` | Maths functions | `math.sqrt(2)`, `math.floor(3.7)` |
| `random` | Random numbers and choices | `random.randint(1, 6)`, `random.choice(["a", "b"])` |
| `datetime` | Dates and times | `datetime.date.today()` |
| `statistics` | Mean, median and more | `statistics.median([3, 1, 2])` |

### Other ways to import

```python
from math import sqrt, pi     # import specific names
print(sqrt(25) * pi)

import statistics as st       # give a module a shorter name
print(st.mean([4, 8, 6]))
```

```text
15.707963267948966
6
```

`from … import …` lets you use names without the module prefix. Use it for a few names you use often; for most modules, plain `import math` keeps it clear where each name comes from.

## Your own modules

Any `.py` file is a module. Put related functions in one file and import them from another file **in the same folder**.

`converters.py`:

```python
"""Unit conversion helpers."""

def km_to_miles(km):
    return km * 0.621371

def kg_to_pounds(kg):
    return kg * 2.20462
```

`main.py`:

```python
import converters

print(f"{converters.km_to_miles(10):.2f} miles")
print(f"{converters.kg_to_pounds(70):.1f} pounds")
```

Running `python main.py` prints `6.21 miles` and `154.3 pounds`.

> [!WARNING]
> Don't name your own files after standard modules, such as `random.py` or `math.py`. Python would import your file instead of the real module, and nothing works.

### if __name__ == "__main__"

When a file is run directly, Python sets the special variable `__name__` to `"__main__"`. When it's imported, `__name__` is the module's name. This lets a file contain test code that runs only when you run the file itself:

```python
def km_to_miles(km):
    return km * 0.621371

if __name__ == "__main__":
    print(km_to_miles(5))   # runs with "python converters.py", not on import
```

## Try it

1. Use `random.choice()` to pick and print a random item from a list of five lunch ideas.
2. Use `math.ceil()` to work out how many 12-seat minibuses are needed for 50 people.
3. Create `greetings.py` with a function `hello(name)`, and use it from another file.

Answers: any one item; 5 minibuses.

## Summary

- Variables created inside a function are local; outside, they're global.
- Functions can read globals, but assigning creates a local variable. Pass values in and return them instead of using `global`.
- `import module` gives you its functions as `module.name`; `from module import name` imports specific names.
- Any `.py` file in the same folder can be imported as a module.
- Code under `if __name__ == "__main__":` runs only when the file is run directly.

## Key terms

- **Scope:** The part of a program where a name can be used.
- **Local variable:** A variable that exists only inside a function.
- **Global variable:** A variable defined outside all functions.
- **Module:** A file of Python code that can be imported.
- **Standard library:** The collection of modules that comes with Python.
