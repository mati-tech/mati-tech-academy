---
title: while loops
module: 3
position: 1
minutes: 25
objectives:
  - Repeat code with a while loop until a condition changes
  - Update variables with += and -=
  - Stop loops with a condition or with break, and avoid infinite loops
skills: [python-control-flow]
sources:
  - title: "Python docs: The while statement"
    url: https://docs.python.org/3/reference/compound_stmts.html#the-while-statement
  - title: "The Python Tutorial: break and continue statements"
    url: https://docs.python.org/3/tutorial/controlflow.html#break-and-continue-statements
  - title: "Python docs: random module"
    url: https://docs.python.org/3/library/random.html
---

## Why this matters

Computers are good at doing the same thing many times without getting bored or making mistakes. A **loop** repeats a block of code. A `while` loop keeps repeating **as long as a condition is true**, which is exactly what you need when you don't know in advance how many times: keep asking until the answer is valid, keep playing until the player guesses right.

## The while loop

```python
count = 5
while count > 0:
    print(count)
    count = count - 1
print("Liftoff!")
```

Output:

```text
5
4
3
2
1
Liftoff!
```

How it works:

1. Python checks the condition `count > 0`.
2. If it's `True`, it runs the indented block, then goes back to step 1.
3. If it's `False`, it skips the block and continues after the loop.

Each time through the block is called an **iteration**.

### Shorter updates: += and -=

Changing a variable based on its own value is so common that Python has shortcuts:

| Long form | Short form |
| --- | --- |
| `count = count - 1` | `count -= 1` |
| `total = total + price` | `total += price` |
| `x = x * 2` | `x *= 2` |

## Looping until the user says stop

```python
total = 0
entry = input("Price (or 'done'): ")
while entry != "done":
    total += float(entry)
    entry = input("Price (or 'done'): ")
print(f"Total: {total:.2f}")
```

```text
Price (or 'done'): 120
Price (or 'done'): 45.5
Price (or 'done'): done
Total: 165.50
```

Notice the pattern: ask **once before** the loop, and ask **again at the end** of each iteration, so the condition always checks the newest answer.

## Infinite loops

If the condition never becomes false, the loop runs forever:

```python
count = 5
while count > 0:
    print(count)
    # forgot: count -= 1
```

This prints `5` endlessly. If your program seems stuck, press **Ctrl + C** in the terminal to stop it, then check that something inside the loop changes the condition.

## while True and break

Sometimes it's clearer to loop "forever" and leave with `break` when you're done. `break` jumps out of the loop immediately:

```python
import random

secret = random.randint(1, 20)
tries = 0

while True:
    guess = int(input("Guess a number from 1 to 20: "))
    tries += 1
    if guess < secret:
        print("Too low.")
    elif guess > secret:
        print("Too high.")
    else:
        print(f"Correct! You needed {tries} tries.")
        break
```

`import random` loads Python's random-number module, and `random.randint(1, 20)` picks a whole number from 1 to 20, so each game is different. You'll learn more about modules in module 4.

> [!TIP]
> Every `while True` loop needs a `break` that will definitely be reached. Before running, ask yourself: "What makes this loop stop?"

## Example: asking until the answer is valid

```python
age = input("Your age: ")
while not age.isdigit():
    print("Please type a whole number.")
    age = input("Your age: ")
age = int(age)
print(f"In 10 years you'll be {age + 10}.")
```

The loop only ends once the answer is made of digits, so `int(age)` can't fail.

## Try it

Write a loop that starts at 1 and keeps doubling a number (1, 2, 4, 8, …), printing each value, while it's less than 1,000. How many numbers does it print?

Answer: 10 numbers, from 1 to 512.

## Summary

- `while condition:` repeats its block as long as the condition is true.
- Something inside the loop must change the condition, or it runs forever (stop it with Ctrl + C).
- `+=` and `-=` update a variable using its own value.
- `while True:` with `break` is useful when the stopping point is in the middle of the loop.

## Key terms

- **Loop:** Code that repeats.
- **Iteration:** One pass through the body of a loop.
- **Infinite loop:** A loop whose condition never becomes false.
- **break:** A statement that leaves the loop immediately.
