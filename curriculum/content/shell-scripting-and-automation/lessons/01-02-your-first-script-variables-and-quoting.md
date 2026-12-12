---
title: "Your first script: variables and quoting"
module: 1
position: 2
minutes: 30
objectives:
  - Create, make executable and run a script with a shebang line
  - Use variables, command substitution and arithmetic
  - Quote correctly with double and single quotes
  - Explain word splitting and why unquoted variables cause bugs
skills: [bash-scripting]
sources:
  - title: "GNU Bash Manual: Quoting"
    url: https://www.gnu.org/software/bash/manual/html_node/Quoting.html
  - title: "Greg's Wiki: Quotes"
    url: https://mywiki.wooledge.org/Quotes
---

## Why this matters

Most shell script bugs come from one thing: **quoting**. A script that works on `report.txt` deletes the wrong files when it meets `my report.txt`. Learning variables and quoting properly from the first day prevents a whole class of nasty, sometimes destructive, bugs.

## A first script

```bash
#!/usr/bin/env bash
# file: hello.sh
name="Mati"
today=$(date +%A)
echo "Hello, $name! Today is $today."
```

```bash
chmod +x hello.sh       # make it executable (once)
./hello.sh
```

```text
Hello, Mati! Today is Saturday.
```

- The first line, the **shebang** `#!/usr/bin/env bash`, tells the system to run the file with Bash (found through `env` wherever it's installed).
- `chmod +x` gives execute permission. Run it with `./hello.sh` (the current folder isn't in your `PATH`), or `bash hello.sh` without the permission.
- `#` starts a comment.

## Variables

- Assign with **no spaces** around `=`: `name="Mati"`. (`name = "Mati"` runs a command called `name`.)
- Read with `$name` or `${name}`. Braces are needed when text follows: `"${name}_backup"`.
- **Command substitution** stores a command's output: `today=$(date +%F)`.
- **Arithmetic** with `$(( ))`: `total=$(( price * count + 5 ))`. Bash arithmetic is **integers only**: `$(( 7 / 2 ))` is 3. Use `bc` or Python for decimals.
- **Environment variables** such as `$HOME`, `$USER` and `$PATH` are available; `export NAME=value` passes a variable on to programs the script starts.

Convention: lowercase names for your own variables; uppercase for environment variables and constants.

## Quoting

| Quotes | Effect | Example |
| --- | --- | --- |
| Double `"..."` | Variables and `$( )` are expanded; spaces are kept | `"Hello, $name"` → `Hello, Mati` |
| Single `'...'` | Everything literal, nothing expanded | `'Hello, $name'` → `Hello, $name` |
| None | Expanded, then **split into words** on spaces and **glob-expanded** (`*`, `?`) | Dangerous with variables |

## Word splitting: the classic bug

```bash
#!/usr/bin/env bash
# file: quoting.sh
file="my report.txt"
touch "$file"

printf 'unquoted: '; printf '[%s] ' $file;   echo
printf 'quoted:   '; printf '[%s] ' "$file"; echo

ls -l $file   2>&1 | head -n 2      # tries to list "my" and "report.txt"
ls "$file"                          # finds the one file
```

```text
unquoted: [my] [report.txt] 
quoted:   [my report.txt] 
ls: cannot access 'my': No such file or directory
ls: cannot access 'report.txt': No such file or directory
my report.txt
```

Unquoted, `$file` became two words, so `ls` looked for two files that don't exist. With `rm $file`, the result could be deleting the wrong files. The rule: **always put variables in double quotes**: `"$file"`, `"$@"`, `"$(command)"`, unless you have a specific reason not to.

## Common mistakes

- **Spaces around `=`** in assignments.
- **Unquoted variables** (`rm $file`, `cd $dir`).
- **Single quotes when you wanted expansion** (`echo '$HOME'`).
- **Windows line endings** (`\r\n`) in scripts edited on Windows: errors like `$'\r': command not found`. Convert with `dos2unix` or your editor's line-ending setting.

## Try it

1. Write `backup-name.sh` that prints a backup file name like `notes_2026-12-12.tar.gz` using a variable `base="notes"` and `date +%F`.
2. What do these print, with `name="Ali"`? (a) `echo "Hi $name"` (b) `echo 'Hi $name'` (c) `echo "Hi ${name}s"` (d) `echo $(( 10 / 4 ))`.

Possible answers: 1. `base="notes"`, `stamp=$(date +%F)`, `echo "${base}_${stamp}.tar.gz"`. 2. (a) `Hi Ali` (b) `Hi $name` (c) `Hi Alis` (d) `2`.

## Summary

- Start scripts with `#!/usr/bin/env bash`, make them executable with `chmod +x`, run with `./script.sh`.
- Assign without spaces; read with `"$var"`; capture output with `$( )`; integer arithmetic with `$(( ))`.
- Double quotes expand variables and keep spaces; single quotes are literal.
- Unquoted variables are split and globbed: quote them.

## Key terms

- **Shebang:** The `#!` first line naming the interpreter.
- **Variable:** A named value in the script.
- **Command substitution:** `$(command)`, replaced by the command's output.
- **Word splitting:** Splitting unquoted expansions on whitespace.
- **Globbing:** Expanding `*` and `?` to matching file names.
