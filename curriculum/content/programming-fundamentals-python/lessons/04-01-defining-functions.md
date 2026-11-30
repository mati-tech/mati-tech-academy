---
title: Defining functions
module: 4
position: 1
minutes: 25
objectives:
  - Define and call your own functions with def
  - Pass information in with parameters and get results back with return
  - Explain the difference between returning and printing
  - Break a problem into small functions
skills: [python-functions]
sources:
  - title: "The Python Tutorial: Defining Functions"
    url: https://docs.python.org/3/tutorial/controlflow.html#defining-functions
  - title: "The Python Tutorial: Default Argument Values"
    url: https://docs.python.org/3/tutorial/controlflow.html#default-argument-values
---

## Why this matters

As programs grow, copying the same lines again and again makes them long and fragile: fix a bug in one copy and the others stay broken. A **function** gives a piece of code a name so you can reuse it. Functions also let you break a big problem into small, understandable steps, which is how all real software is built.

## Defining and calling a function

You've already used functions such as `print()`, `len()` and `input()`. Now you'll write your own:

```python
def greet():
    print("Hello!")
    print("Welcome to the course.")

greet()
greet()
```

- `def` starts the **definition**, followed by the name, brackets and a colon.
- The indented lines are the function's **body**.
- Defining a function doesn't run it. **Calling** it, `greet()`, does. Here it runs twice.

Define a function **before** the line that calls it, or you'll get a `NameError`.

## Parameters: passing information in

```python
def greet(name):
    print(f"Hello, {name}!")

greet("Anna")
greet("Ivan")
```

`name` is a **parameter**: a variable that receives a value when the function is called. The value you pass, `"Anna"`, is the **argument**. A function can have several parameters, separated by commas:

```python
def describe(item, price, quantity):
    print(f"{quantity} x {item} = {price * quantity} rubles")

describe("pen", 45, 3)
```

This prints `3 x pen = 135 rubles`.

## return: getting a result back

Most useful functions **calculate** something and give the result back with `return`:

```python
def celsius_to_fahrenheit(c):
    return c * 9 / 5 + 32

temp = celsius_to_fahrenheit(25)
print(temp)
print(celsius_to_fahrenheit(100) - celsius_to_fahrenheit(0))
```

```text
77.0
180.0
```

`return` ends the function immediately and hands the value back to the caller, which can store it, print it or use it in another calculation.

### Returning is not printing

```python
def add_print(a, b):
    print(a + b)

def add_return(a, b):
    return a + b

x = add_print(2, 3)     # shows 5
y = add_return(2, 3)    # shows nothing
print(x, y)
```

The last line prints `None 5`. `add_print` showed the result but gave nothing back, so `x` is `None`. `add_return` gave the value back, so `y` can be used for more calculations. **Prefer return**: let the caller decide whether to print.

## Default values

A parameter can have a default value, used when the caller leaves it out:

```python
def price_with_discount(price, percent=10):
    return price * (100 - percent) / 100

print(price_with_discount(1000))       # 900.0, uses the default 10%
print(price_with_discount(1000, 25))   # 750.0
```

## Docstrings

A string on the first line of the body describes what the function does. It's called a **docstring**, and tools (and `help()`) show it:

```python
def average(numbers):
    """Return the average of a list of numbers."""
    return sum(numbers) / len(numbers)
```

## Breaking a problem into functions

Suppose you're writing a program that reads a price and a quantity, adds VAT and prints a receipt. Instead of one long block, split it into steps that each do one job:

```python
VAT_RATE = 20  # percent

def read_number(prompt):
    """Ask until the user types a whole number, then return it."""
    text = input(prompt)
    while not text.isdigit():
        text = input("Please type a whole number: ")
    return int(text)

def add_vat(amount):
    """Return the amount with VAT added."""
    return amount * (100 + VAT_RATE) / 100

def print_receipt(net, gross):
    print(f"Net:   {net:.2f}")
    print(f"VAT:   {gross - net:.2f}")
    print(f"Total: {gross:.2f}")

price = read_number("Price: ")
quantity = read_number("Quantity: ")
net = price * quantity
print_receipt(net, add_vat(net))
```

```text
Price: 250
Quantity: 4
Net:   1000.00
VAT:   200.00
Total: 1200.00
```

Each function is short, has a clear name, and can be tested and reused on its own. (`VAT_RATE` is in capitals because it's a **constant**, a value that doesn't change while the program runs.)

## Try it

1. Write `square(n)` that returns `n * n`, and print `square(7)`.
2. Write `is_even(n)` that returns `True` or `False`.
3. Write `full_name(first, last)` that returns the two names joined with a space, then print the result in uppercase.

## Summary

- `def name(parameters):` defines a function; `name(arguments)` calls it.
- Parameters receive values; `return` sends a result back and ends the function.
- A function without `return` gives back `None`.
- Default values make parameters optional.
- Split programs into small functions that each do one job, with clear names and docstrings.

## Key terms

- **Function:** A named block of code that can be called many times.
- **Parameter:** A variable in a function definition that receives a value.
- **Argument:** The value passed to a function when it is called.
- **Return value:** The result a function gives back with return.
- **Docstring:** A string at the start of a function that describes what it does.
- **Constant:** A value that doesn't change while the program runs, named in capitals.
