---
title: Your first program
module: 1
position: 2
minutes: 20
objectives:
  - Print text and numbers with print()
  - Explain your code with comments
  - Run a Python script from the terminal
skills: [python-running-programs]
sources:
  - title: "The Python Tutorial: An Informal Introduction to Python"
    url: https://docs.python.org/3/tutorial/introduction.html
  - title: "Python docs: Built-in functions (print)"
    url: https://docs.python.org/3/library/functions.html#print
---

## Why this matters

Every program needs a way to show you what it's doing. In Python, that's `print()`. You'll use it in almost every program you write, and later it becomes one of your best tools for finding bugs. In this lesson you'll also learn to leave notes in your code and to run programs from the terminal, the way professional developers do.

## print()

`print()` shows whatever you put between its brackets:

```python
print("Hello, world!")
print(42)
print(3.5 * 2)
```

Output:

```text
Hello, world!
42
7.0
```

### Strings: text in quotes

Text in Python is called a **string**, and it goes inside quotation marks. Single and double quotes both work, as long as they match:

```python
print("I'm learning Python")
print('She said "hi"')
```

Use double quotes when the text contains an apostrophe, and single quotes when it contains double quotes.

### Printing several things

Separate items with commas. `print()` puts a space between them:

```python
print("Minutes in a day:", 24 * 60)
print("Python", "is", "fun")
```

Output:

```text
Minutes in a day: 1440
Python is fun
```

An empty `print()` prints a blank line, which helps make output readable.

## Comments

A **comment** starts with `#`. Python ignores everything from `#` to the end of the line. Comments are notes for people, including you next month:

```python
# Calculate the number of seconds in an hour
seconds = 60 * 60
print(seconds)  # 3600
```

Good comments explain **why** you did something, not what is already obvious from the code.

## Running a script from the terminal

The Run button in VS Code is convenient, but you should also know how to run a program yourself:

1. Open a terminal (in VS Code: **Terminal → New Terminal**; it starts in your project folder).
2. Make sure you're in the folder that contains the file. Use `pwd` and `ls` (from Computer Fundamentals) to check, and `cd` to move.
3. Type `python` (or `python3` on Mac and Linux) followed by the file name:

```bash
python hello.py
```

## Common mistakes

| You wrote | What happens | Fix |
| --- | --- | --- |
| `print("Hello)` | `SyntaxError`: the string never ends | Close the quotes: `"Hello"` |
| `Print("Hello")` | `NameError: name 'Print' is not defined` | Python is case-sensitive: `print` |
| `print "Hello"` | `SyntaxError` | Brackets are required: `print("Hello")` |
| `python hello.py` in the wrong folder | `can't open file … No such file or directory` | `cd` into the folder with the file |

## Example: a business card

Create `card.py`:

```python
# My business card
print("==========================")
print("  Anna Petrova")
print("  Junior Python developer")
print("  anna@example.com")
print("==========================")
```

Run it with `python card.py`. The output is a small card drawn with text.

## Try it

Write `about_me.py` that prints three lines: your name, the city you live in, and how many hours you plan to study per week multiplied by 4 (the hours per month), using a calculation inside `print()`. Add one comment. Run it from the terminal.

## Summary

- `print()` shows text and numbers; separate several items with commas.
- Strings go in matching single or double quotes.
- Comments start with `#` and are ignored by Python.
- Run a script with `python file.py` (or `python3 file.py`) from the folder that contains it.

## Key terms

- **Function:** A named piece of code that does a job, like `print()`.
- **String:** Text, written inside quotation marks.
- **Comment:** A note in the code after `#`, ignored by Python.
- **Case-sensitive:** Upper- and lowercase letters count as different, so `Print` is not `print`.
