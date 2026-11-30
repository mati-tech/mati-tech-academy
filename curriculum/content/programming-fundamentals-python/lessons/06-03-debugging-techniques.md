---
title: Debugging techniques
module: 6
position: 3
minutes: 30
objectives:
  - Follow a step-by-step process to find a bug
  - Use print debugging to see what the program is really doing
  - Use the VS Code debugger with breakpoints and stepping
skills: [debugging]
sources:
  - title: "VS Code docs: Python debugging in VS Code"
    url: https://code.visualstudio.com/docs/python/debugging
  - title: "VS Code docs: Debugging (breakpoints, stepping, variables)"
    url: https://code.visualstudio.com/docs/debugtest/debugging
  - title: "Python docs: Built-in functions (breakpoint)"
    url: https://docs.python.org/3/library/functions.html#breakpoint
---

## Why this matters

A **bug** is a mistake in a program. Some bugs crash the program with a traceback; the harder ones don't crash at all, they just give the wrong answer. Debugging is a big part of every developer's day, and the difference between a beginner and a professional is mostly method: professionals don't guess, they **look**.

## A debugging process

1. **Reproduce it.** Find the exact input that causes the problem, so you can test every fix with it.
2. **Read the error**, if there is one: the last line of the traceback, then the line number (module 1).
3. **Compare what you expect with what happens.** Which value is wrong, and where does it first go wrong?
4. **Look inside**: print values or use the debugger, rather than staring at the code.
5. **Change one thing**, run again, and check.
6. **Add a test** for the case that failed, so the bug can't return.

This is the same troubleshooting method you learned in Computer Fundamentals, applied to code.

## A program with a bug

This function should return the average of the numbers above zero, ignoring zeros and negatives. It runs without errors, but the answer is wrong:

```python
def positive_average(numbers):
    total = 0
    count = 0
    for i in range(1, len(numbers)):
        if numbers[i] > 0:
            total += numbers[i]
            count += 1
    return total / count

print(positive_average([4, -2, 6, 0, 8]))
```

Expected: (4 + 6 + 8) ÷ 3 = 6.0. Actual output: `7.0`. Where does it go wrong?

## Print debugging

The quickest way to look inside: add `print()` calls that show the values at each step. An f-string with `=` prints the name and the value together:

```python
def positive_average(numbers):
    total = 0
    count = 0
    for i in range(1, len(numbers)):
        print(f"{i=} {numbers[i]=} {total=} {count=}")
        if numbers[i] > 0:
            total += numbers[i]
            count += 1
    return total / count

print(positive_average([4, -2, 6, 0, 8]))
```

```text
i=1 numbers[i]=-2 total=0 count=0
i=2 numbers[i]=6 total=0 count=0
i=3 numbers[i]=0 total=6 count=1
i=4 numbers[i]=8 total=6 count=1
7.0
```

The output shows it immediately: `i` starts at **1**, so the first number, 4, is never looked at. The fix is `range(len(numbers))`, or better, loop over the items directly with `for n in numbers:`. Remove the debugging prints when you're done.

> [!TIP]
> Before changing code, say out loud (or to a rubber duck on your desk) what each line should do. Explaining it step by step often reveals the bug. Programmers really call this **rubber duck debugging**.

## The VS Code debugger

Print debugging is quick, but the **debugger** lets you pause the program and look at **every** variable without changing the code.

1. **Set a breakpoint:** click in the margin just left of a line number. A red dot appears. The program will pause **before** running that line.
2. **Start debugging:** press **F5** (or use the arrow next to the Run button and choose **Python Debugger: Debug Python File**). If asked for a configuration, choose **Python File**.
3. When the program pauses, the **Variables** panel on the left shows the current value of every variable.
4. Control the program with the toolbar or keys:

| Key | Action | What it does |
| --- | --- | --- |
| **F10** | Step Over | Run the current line and pause on the next one |
| **F11** | Step Into | Go inside the function called on this line |
| **Shift + F11** | Step Out | Finish the current function and pause after it returns |
| **F5** | Continue | Run until the next breakpoint |
| **Shift + F5** | Stop | End the debugging session |

Set a breakpoint on the `if` line in `positive_average`, press F5, and keep pressing F10. Watch `i`, `total` and `count` change in the Variables panel: you'll see the loop skip the first item.

You can also hover over a variable in the editor to see its value while paused.

> [!NOTE]
> Without VS Code, Python's built-in `breakpoint()` function pauses the program in the terminal debugger (pdb). Type `p total` to print a variable, `n` for the next line, `c` to continue and `q` to quit.

## Common bugs to look for first

| Bug | Symptom | Example |
| --- | --- | --- |
| Off-by-one | First or last item missing | `range(1, len(items))` |
| Wrong indentation | Something happens too often or only once | `return` inside the loop instead of after it |
| String instead of number | `"5" + "5"` gives `"55"`; comparisons behave oddly | forgetting `int(input())` |
| `=` instead of `==` | `SyntaxError` in a condition | `if x = 5:` |
| Changing the wrong variable | A value never updates | `totl += price` creates a new variable |
| Unhandled empty case | `ZeroDivisionError`, `IndexError` | average of an empty list |

Our function has a second bug from this list. What happens with `positive_average([-1, 0])`? `count` stays 0 and the division fails with `ZeroDivisionError`. A fully fixed version:

```python
def positive_average(numbers):
    positives = [n for n in numbers if n > 0]
    if not positives:
        return 0
    return sum(positives) / len(positives)

assert positive_average([4, -2, 6, 0, 8]) == 6.0
assert positive_average([-1, 0]) == 0
assert positive_average([]) == 0
print("All tests passed")
```

## Try it

Copy the first buggy version of `positive_average` into VS Code. Find the bug twice: once with print debugging and once with a breakpoint and F10. Which did you find easier?

## Summary

- Reproduce the bug, read the error, compare expected and actual values, look inside, change one thing at a time, add a test.
- Print debugging: `print(f"{x=}")` shows names and values.
- The debugger pauses at breakpoints; F10 steps over, F11 steps into, F5 continues, and the Variables panel shows every value.
- Check common causes first: off-by-one, indentation, strings vs numbers, empty inputs.

## Key terms

- **Bug:** A mistake in a program that makes it crash or give wrong results.
- **Debugging:** Finding and fixing bugs.
- **Breakpoint:** A marked line where the debugger pauses the program.
- **Step over:** Run one line and pause on the next.
- **Off-by-one error:** A loop or index that's one too far or one too short.
