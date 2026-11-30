---
title: Files, folders and formats
module: 3
position: 2
minutes: 25
objectives:
  - Read a file path on Windows, macOS and Linux
  - Create a clear folder structure and name files well
  - Recognise common file formats by their extension
skills: [file-management]
sources:
  - title: "Microsoft Learn: Naming files, paths and namespaces"
    url: https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file
  - title: "Wikipedia: Filename extension"
    url: https://en.wikipedia.org/wiki/Filename_extension
---

## Why this matters

"I saved it somewhere…" is one of the most common ways people lose time. A clear folder structure and good file names make your work easy to find, easy to back up and easy to share. Programmers deal with files and paths every day, so this habit pays off for the rest of the course.

## Files and folders

A **file** is a named piece of data on storage: a document, a photo, a program. A **folder** (also called a **directory**) holds files and other folders. Folders inside folders form a **tree**.

### Paths

A **path** is the address of a file: the list of folders you go through to reach it.

| System | Example path |
| --- | --- |
| Windows | `C:\Users\Anna\Documents\Study\notes.txt` |
| macOS | `/Users/anna/Documents/Study/notes.txt` |
| Linux | `/home/anna/Documents/Study/notes.txt` |

Windows separates folders with a backslash `\` and starts with a drive letter like `C:`. macOS and Linux use a forward slash `/` and start from the top folder, called the **root**, written `/`.

## File formats and extensions

The **extension** is the part of the name after the last dot. It tells the OS and you what kind of data is inside and which app should open it.

| Extension | What it is |
| --- | --- |
| `.txt` | Plain text |
| `.docx` | Word document |
| `.pdf` | Document that looks the same everywhere |
| `.xlsx` | Spreadsheet |
| `.jpg` / `.png` | Photo / image (lossy / lossless) |
| `.mp3` / `.mp4` | Audio / video |
| `.zip` | Compressed archive of files |
| `.exe` | Windows program |
| `.py` / `.html` | Python program / web page |

> [!WARNING]
> Windows hides extensions by default, so `invoice.pdf.exe` can look like `invoice.pdf`. Turn extensions on: in File Explorer choose **View → Show → File name extensions**. On a Mac: **Finder → Settings → Advanced → Show all filename extensions**.

## Naming files well

- **Be descriptive:** `2026-11-30-networking-notes.txt` beats `new file (3).txt`.
- **Put dates as year-month-day** (`2026-11-30`) so files sort in date order.
- **Avoid special characters.** Windows doesn't allow `< > : " / \ | ? *` in names, and they cause trouble elsewhere too. Hyphens and underscores are safe.
- **Watch upper and lower case.** Windows treats `Notes.txt` and `notes.txt` as the same name; Linux treats them as two different files. Pick one style (lowercase is simplest) and stick to it.
- **Never name a file `final-final-v2`.** Use version numbers or dates instead: `essay-v1`, `essay-v2`.

## A folder structure that works

```text
Documents/
  Study/
    computer-fundamentals/
      notes/
      homework/
    python/
  Work/
  Personal/
    photos/
    documents/
```

The rule of thumb: group by **project or area** first, then by type. Keep the Desktop and Downloads folders for temporary things, and empty them regularly.

> [!TIP]
> Keep a copy of important files somewhere other than your computer, such as cloud storage or an external drive. A good folder structure makes this easy: back up the whole `Documents` folder.

## Try it

Open your file manager (File Explorer, Finder or Files). Find a file you worked on recently. Write down its full path and its extension. Then turn on file extensions if they were hidden.

## Summary

- Files hold data; folders hold files and other folders in a tree.
- A path is a file's address. Windows uses `\` and drive letters; macOS and Linux use `/`.
- The extension shows the file type. Turn on extensions so you can't be tricked.
- Use descriptive names, year-month-day dates, no special characters, and a structure grouped by project.

## Key terms

- **File:** A named piece of data on storage.
- **Folder (directory):** A container for files and other folders.
- **Path:** The address of a file, listing the folders that lead to it.
- **Root:** The top folder of a file system.
- **Extension:** The end of a file name, after the last dot, showing the file type.
