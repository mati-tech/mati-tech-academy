---
title: Reading and writing files
module: 6
position: 1
minutes: 30
objectives:
  - Write, append and read text files with open() and with
  - Process a file line by line
  - Read and write CSV files with the csv module
  - Explain where Python looks for a file (the working directory)
skills: [python-files-exceptions]
sources:
  - title: "The Python Tutorial: Reading and Writing Files"
    url: https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files
  - title: "Python docs: csv module"
    url: https://docs.python.org/3/library/csv.html
---

## Why this matters

Everything you've stored so far disappears when the program ends, because variables live in RAM. To keep data (a to-do list, high scores, a log of expenses), a program must write it to a **file** in storage and read it back next time. Files are also how programs exchange data: spreadsheets, exports from websites and data sets often come as text or CSV files.

## Writing a text file

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("First line\n")
    f.write("Second line\n")
print("Saved.")
```

- `open(name, mode, encoding)` opens a file. Mode `"w"` means **write**: create the file, or **replace** it if it exists.
- `with … as f:` gives you the open file as `f` and **closes it automatically** at the end of the block, even if an error happens. Always use `with`.
- `f.write()` doesn't add line breaks by itself; add `"\n"` where you want a new line.
- `encoding="utf-8"` makes sure text in any language (Russian, emoji, accents) is saved correctly on every operating system.

## Reading a text file

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("First line\nSecond line\n")

with open("notes.txt", "r", encoding="utf-8") as f:
    content = f.read()
print(content)
```

Mode `"r"` (**read**) is the default. `f.read()` returns the whole file as one string.

More often you want to go through a file **line by line**:

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("milk\nbread\n\neggs\n")

items = []
with open("notes.txt", encoding="utf-8") as f:
    for line in f:
        line = line.strip()       # remove the "\n" and spaces
        if line:                  # skip empty lines
            items.append(line)
print(items)
```

Output: `['milk', 'bread', 'eggs']`

Each line ends with `"\n"`, so `.strip()` is almost always the first thing you do with it.

## Appending

Mode `"a"` (**append**) adds to the end of the file instead of replacing it, which is perfect for logs:

```python
with open("log.txt", "a", encoding="utf-8") as f:
    f.write("Program started\n")
```

| Mode | Meaning | If the file exists | If it doesn't |
| --- | --- | --- | --- |
| `"r"` | read | reads it | `FileNotFoundError` |
| `"w"` | write | **erases** it and starts again | creates it |
| `"a"` | append | adds to the end | creates it |

> [!WARNING]
> Mode `"w"` erases the file's contents the moment it's opened. Double-check the mode before writing to a file that matters.

## Where does Python look for the file?

A plain name like `"notes.txt"` is a **relative path**: Python looks in the **current working directory**, the folder the terminal was in when you started the program, not necessarily the folder of your `.py` file. If you get `FileNotFoundError` for a file you can see, check with `pwd` where the terminal is, or `cd` into your project folder first. VS Code's terminal normally starts in the folder you opened, which is why opening your project folder (File → Open Folder) helps.

## CSV files

A **CSV** (comma-separated values) file stores a table as text: one row per line, values separated by commas. Spreadsheet programs can open and save it.

```text
name,score
Anna,87
Ivan,72
Olga,95
```

Python's `csv` module handles the details (such as values that contain commas) for you.

### Writing CSV

```python
import csv

rows = [["name", "score"], ["Anna", 87], ["Ivan", 72], ["Olga", 95]]
with open("scores.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(rows)
print("scores.csv written")
```

Pass `newline=""` when opening CSV files; the csv module manages line endings itself, and without it you can get blank lines between rows on Windows.

### Reading CSV

`csv.DictReader` uses the first row as column names and gives you each row as a dictionary:

```python
import csv

with open("scores.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["name", "score"], ["Anna", 87], ["Ivan", 72], ["Olga", 95]])

total = 0
count = 0
with open("scores.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        score = int(row["score"])     # values from files are always strings
        print(f"{row['name']}: {score}")
        total += score
        count += 1
print(f"Average: {total / count:.1f}")
```

```text
Anna: 87
Ivan: 72
Olga: 95
Average: 84.7
```

Just like `input()`, everything read from a file is a **string**: convert numbers with `int()` or `float()`.

## Example: a to-do list that remembers

```python
FILE = "todo.txt"

def load_tasks():
    tasks = []
    try:
        with open(FILE, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    tasks.append(line.strip())
    except FileNotFoundError:
        pass                      # first run: no file yet
    return tasks

def save_tasks(tasks):
    with open(FILE, "w", encoding="utf-8") as f:
        for task in tasks:
            f.write(task + "\n")

tasks = load_tasks()
print(f"Saved tasks: {len(tasks)}")
new = input("New task (Enter to skip): ").strip()
if new:
    tasks.append(new)
    save_tasks(tasks)
for number, task in enumerate(tasks, start=1):
    print(f"{number}. {task}")
```

Run it several times: the tasks are still there. The `try … except FileNotFoundError` part handles the very first run, when the file doesn't exist yet; the next lesson explains it.

## Try it

1. Write a program that asks for three favourite films and saves them to `films.txt`, one per line.
2. Write a second program that reads `films.txt` and prints the films numbered 1–3.
3. Create `expenses.csv` with columns `item,amount` and four rows, then write a program that prints the total amount.

## Summary

- Open files with `with open(name, mode, encoding="utf-8") as f:`; the file closes automatically.
- `"r"` reads, `"w"` writes (erasing the old content), `"a"` appends.
- Loop over a file to get its lines, and `.strip()` each one.
- Relative file names are looked up in the current working directory.
- Use the `csv` module with `newline=""`; `DictReader` gives rows as dictionaries of strings.

## Key terms

- **File mode:** How a file is opened: read (`r`), write (`w`) or append (`a`).
- **with statement:** Opens a resource and closes it automatically at the end of the block.
- **Working directory:** The folder a program is run from, where relative paths start.
- **CSV:** A text format for tables, with values separated by commas.
- **Encoding:** The rule for turning text into bytes; use UTF-8.
