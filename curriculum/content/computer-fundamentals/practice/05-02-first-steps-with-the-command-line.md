---
title: Build a folder tree from the terminal
kind: lab
submit: [text, file]
points: 15
minutes: 30
---

## Task

Using **only the terminal** (PowerShell on Windows, Terminal on macOS or Linux):

1. Go to your home folder and show where you are.
2. Create this structure:

```text
cf-lab/
  notes/
  homework/
    week1/
```

3. Inside `notes`, create a file `commands.txt` that contains the text `pwd ls cd mkdir cat`.
4. Display the content of `commands.txt`.
5. Move into `homework/week1`, then go back up to `cf-lab` using `cd ..` twice, and list its contents.

## What to hand in

Either a screenshot of your terminal showing all the commands and their output, or the commands and output copied as text. Also answer: what is the full path of `commands.txt` on your computer?

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct folder structure created from the terminal | 5 |
| commands.txt created with the right content and displayed | 4 |
| Navigation with cd and cd .., with ls shown | 4 |
| Correct full path of commands.txt | 2 |

## Hints

If a command says "not recognised", check you're in PowerShell (not the old Command Prompt) and check the spelling. Use Tab to complete folder names.
