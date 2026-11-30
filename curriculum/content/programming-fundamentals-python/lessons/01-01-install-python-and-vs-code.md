---
title: Install Python and VS Code
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Install Python 3 and check that it works from the terminal
  - Install VS Code and its Python extension
  - Run Python code in the interactive shell and in the editor
skills: [python-running-programs]
sources:
  - title: "Python docs: Using Python on Windows"
    url: https://docs.python.org/3/using/windows.html
  - title: "Python docs: Using Python on macOS"
    url: https://docs.python.org/3/using/mac.html
  - title: "VS Code docs: Getting Started with Python in VS Code"
    url: https://code.visualstudio.com/docs/python/python-tutorial
---

## Why this matters

**Python** is one of the most widely used programming languages: it runs websites, automates boring tasks, analyses data and powers machine learning. It's also one of the friendliest languages to start with, because its code reads almost like English. Before you can write any, you need two tools: **Python itself**, which runs your code, and an **editor**, where you write it.

## What you are installing

| Tool | What it does |
| --- | --- |
| **Python** | The **interpreter**: the program that reads your Python code and carries it out |
| **VS Code** (Visual Studio Code) | A free code editor from Microsoft, with colours, suggestions and a built-in terminal |
| **Python extension for VS Code** | Teaches VS Code about Python: running files, finding mistakes, debugging |

This course works with any supported Python 3 version (3.12 or newer is a good choice). The examples were tested with current Python 3.

## Step 1: install Python

### Windows

1. Open the **Microsoft Store**, search for **Python install manager** and click **Install**. (You can also download it from [python.org/downloads](https://www.python.org/downloads/).)
2. Open **Terminal** (right-click Start → Terminal) and type:

```bash
python --version
```

You should see something like `Python 3.15.2`. If the install manager asks to install a Python version the first time, answer **yes**.

> [!NOTE]
> On Windows, the commands `python` and `py` both start Python. This course writes `python`. If `python` opens the Microsoft Store instead of running Python, open **Settings → Apps → Advanced app settings → App execution aliases** and make sure the Python aliases are switched on.

### macOS

1. Download the macOS installer from [python.org/downloads](https://www.python.org/downloads/) and double-click the `.pkg` file.
2. When it finishes, open the new **Python 3.x** folder in Applications and double-click **Install Certificates.command** (this lets Python make secure internet connections).
3. Open **Terminal** and type:

```bash
python3 --version
```

> [!WARNING]
> On macOS and Linux, type **`python3`**, not `python`. The plain `python` command may not exist or may start a different program. Everywhere this course says `python`, use `python3` on Mac and Linux.

### Linux (Ubuntu)

Python 3 is usually already installed. Check with `python3 --version`. If it's missing, install it:

```bash
sudo apt update
sudo apt install python3
```

## Step 2: install VS Code and the Python extension

1. Download VS Code from [code.visualstudio.com](https://code.visualstudio.com/) and install it.
2. Open VS Code, click the **Extensions** icon in the left bar (four squares), search for **Python**, and install the extension published by **Microsoft**.

## Step 3: try the interactive shell

Python has an **interactive shell** (also called the **REPL**): you type one line, it runs it immediately and shows the result. Start it by typing `python` (Windows) or `python3` (Mac, Linux) in the terminal. The prompt changes to `>>>`:

```python
>>> 2 + 3
5
>>> print("Hello!")
Hello!
```

Type `exit()` and press Enter to leave the shell. The shell is great for quick experiments; for real programs, you write a file.

## Step 4: run your first file in VS Code

1. Create a folder for this course, for example `python-course` in your Documents folder.
2. In VS Code choose **File → Open Folder** and open it.
3. Create a new file called **`hello.py`** (the `.py` extension tells VS Code it's Python) and type:

```python
print("Hello from VS Code!")
```

4. Save the file (**Ctrl + S**, or **Cmd + S** on a Mac) and click the **Run Python File** ▷ button in the top-right corner of the editor.

A terminal opens at the bottom and shows `Hello from VS Code!`. You just ran your first Python program.

## Try it

In the interactive shell, work out how many minutes there are in a week. (Hint: `7 * 24 * 60`.) Then change `hello.py` so it prints your name, and run it again.

Expected result: `10080`, and your name printed in the VS Code terminal.

## Summary

- Python is the interpreter that runs your code; VS Code is where you write it.
- Check the installation with `python --version` (Windows) or `python3 --version` (Mac, Linux).
- The interactive shell (`>>>`) runs one line at a time; leave it with `exit()`.
- Programs are saved in `.py` files and run with the Run Python File button.

## Key terms

- **Python:** A popular, beginner-friendly programming language.
- **Interpreter:** The program that reads Python code and carries it out.
- **Editor:** A program for writing code, such as VS Code.
- **Interactive shell (REPL):** A prompt (`>>>`) where Python runs each line as you type it.
- **Script:** A Python program saved in a `.py` file.
