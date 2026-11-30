---
title: How programs run
module: 1
position: 3
minutes: 20
objectives:
  - Explain source code, the interpreter and how Python runs a file
  - Tell syntax errors from runtime errors
  - Read a traceback to find where and why a program failed
skills: [python-running-programs, debugging]
sources:
  - title: "The Python Tutorial: Errors and Exceptions"
    url: https://docs.python.org/3/tutorial/errors.html
  - title: "Python docs: Glossary"
    url: https://docs.python.org/3/glossary.html
---

## Why this matters

Every programmer, including the best, sees error messages every day. Beginners often panic and close them; experienced developers read them, because the message usually says exactly what went wrong and on which line. Knowing how Python runs your code makes these messages make sense.

## From your file to a running program

The text you write in a `.py` file is called **source code**. A computer's processor can't run it directly. When you type `python hello.py`:

1. The **interpreter** reads your whole file and checks that it follows Python's grammar rules (its **syntax**).
2. If it does, Python translates it into simpler instructions (**bytecode**) and runs them.
3. The program runs **from top to bottom, one line at a time**, unless the code tells it to jump (you'll learn how in later modules).
4. When the last line has run, the program ends.

```python
print("First")
print("Second")
print("Third")
```

This always prints First, Second, Third in that order. Order matters.

## Two kinds of errors

### Syntax errors: Python can't understand the code

A **syntax error** means the code breaks Python's grammar, like a sentence with missing punctuation. Python finds it **before running anything**, so not even the first line runs:

```text
  File "/home/anna/greet.py", line 1
    print("Hello"
         ^
SyntaxError: '(' was never closed
```

The message gives the **file**, the **line number**, a `^` arrow near the problem, and a description.

### Runtime errors (exceptions): something goes wrong while running

A **runtime error**, called an **exception** in Python, happens while the program is running. The lines before it **do run**:

```python
price = 120
people = 0
print("Splitting the bill...")
share = price / people
print(share)
```

Output:

```text
Splitting the bill...
Traceback (most recent call last):
  File "/home/anna/bill.py", line 4, in <module>
    share = price / people
            ~~~~~~^~~~~~~~
ZeroDivisionError: division by zero
```

"Splitting the bill..." was printed, then line 4 failed, and line 5 never ran.

## Reading a traceback

The report Python prints is called a **traceback**. Read it **from the bottom up**:

1. **The last line** names the error type and gives a description: `ZeroDivisionError: division by zero`.
2. **The lines above** show where it happened: the file, `line 4`, and the code on that line, with `^` marks under the part that failed.

Common error types you'll meet early:

| Error | Usual cause |
| --- | --- |
| `SyntaxError` | Missing bracket, quote or colon; a typo in the code's structure |
| `NameError` | Using a name Python doesn't know, often a typo: `nmae` instead of `name` |
| `TypeError` | Combining values that don't fit, like adding text to a number |
| `ZeroDivisionError` | Dividing by zero |
| `IndentationError` | Wrong spaces at the start of a line (more on this in module 2) |

> [!TIP]
> When you don't understand an error, copy its **last line** into a search engine. Remove anything specific to your program, such as your variable names, and you'll usually find an explanation in seconds.

## Example: fixing a NameError

```python
name = "Anna"
print("Hello,", nmae)
```

```text
Traceback (most recent call last):
  File "/home/anna/hello.py", line 2, in <module>
    print("Hello,", nmae)
                    ^^^^
NameError: name 'nmae' is not defined
```

Bottom line: Python doesn't know `nmae`. Line 2. The arrows point at `nmae`. It's a typo: change it to `name` and the program works. (Newer Python versions often add a hint such as "Did you mean: 'name'?")

## Try it

Make each of these mistakes on purpose in a small file, run it, and read the traceback from the bottom up: a missing closing quote, `print(10 / 0)`, and printing a variable you never created. For each one, note the error type and the line number.

## Summary

- Source code is the text you write; the interpreter checks it and runs it from top to bottom.
- Syntax errors stop the program before it starts; exceptions happen while it runs.
- Read a traceback from the bottom: error type and message first, then the file and line.
- Most early errors are typos, missing brackets or quotes, or dividing by zero.

## Key terms

- **Source code:** The program text you write.
- **Syntax:** The grammar rules of a programming language.
- **Syntax error:** Code that breaks the grammar rules, found before the program runs.
- **Exception:** An error that happens while the program is running.
- **Traceback:** Python's report of where and why an exception happened.
