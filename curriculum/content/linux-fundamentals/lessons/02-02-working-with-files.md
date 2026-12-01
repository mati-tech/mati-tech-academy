---
title: Working with files
module: 2
position: 2
minutes: 30
objectives:
  - Create, copy, move, rename and delete files and directories
  - Use wildcards to work with many files at once
  - Find files by name, type, size and age with find
  - Pack and compress files with tar
skills: [linux-shell-files]
sources:
  - title: "man7.org: cp(1)"
    url: https://man7.org/linux/man-pages/man1/cp.1.html
  - title: "man7.org: find(1)"
    url: https://man7.org/linux/man-pages/man1/find.1.html
  - title: "GNU Bash Reference Manual: Filename Expansion (wildcards)"
    url: https://www.gnu.org/software/bash/manual/bash.html#Filename-Expansion
---

## Why this matters

Managing files is the most common thing you'll do in a terminal: organising projects, backing up configuration before changing it, cleaning up old logs. The shell lets you handle hundreds of files with one command. That power needs care, because the shell assumes you mean what you type: there's no Recycle Bin.

## Creating

```bash
mkdir projects
mkdir -p projects/website/css
touch projects/website/index.html
ls -R projects
```

- `mkdir` makes a directory; `-p` creates all missing parent directories and doesn't complain if they exist.
- `touch` creates an empty file (or updates the modification time of an existing one).
- `ls -R` lists recursively.

## Copying, moving, renaming

```bash
mkdir -p backup projects/website
echo "hello" > projects/website/index.html
cp projects/website/index.html backup/
cp -r projects backup/projects-copy
mv backup/index.html backup/index-old.html
mv backup/index-old.html projects/
ls backup projects
```

| Command | Does |
| --- | --- |
| `cp source target` | Copy a file |
| `cp -r dir target` | Copy a directory and everything in it |
| `mv source target` | Move **or rename** (renaming is moving to a new name) |

If the target is an existing directory, the file goes inside it. If the target is an existing **file**, `cp` and `mv` **overwrite it without asking**. Add `-i` (interactive) to be asked first.

> [!TIP]
> Before editing a configuration file, copy it: `cp /etc/ssh/sshd_config ~/sshd_config.backup`. If the change goes wrong, copy it back.

## Deleting

```bash
mkdir -p old/logs
touch old/notes.txt old/logs/a.log
rm old/notes.txt
rm -r old
rmdir --help | head -1
```

- `rm file` deletes a file; `rm -r dir` deletes a directory and **everything inside it**.
- `rmdir dir` deletes a directory only if it's empty (a safer choice).

> [!WARNING]
> Deleted files are gone: there's no Bin in the terminal. Be especially careful with `rm -r`, with `-f` (force: don't ask, ignore errors), and with wildcards. Run `ls` with the same pattern first to see exactly what would be deleted. Never run `rm -rf` with a path you haven't checked.

## Wildcards

The shell expands **wildcards** (globs) into matching file names before running the command:

| Pattern | Matches |
| --- | --- |
| `*` | Any number of any characters: `*.txt` is every `.txt` file |
| `?` | Exactly one character: `report?.pdf` matches `report1.pdf` but not `report10.pdf` |
| `[abc]` | One of the listed characters: `photo[123].jpg` |

```bash
touch report1.pdf report2.pdf report10.pdf notes.txt todo.txt
ls *.txt
ls report?.pdf
mkdir -p docs
mv *.pdf docs/
ls docs
```

## Finding files

`find` searches a directory tree for files matching conditions:

```bash
mkdir -p projects/site && touch projects/site/index.html projects/site/about.html projects/notes.md
find projects -name "*.html"
find . -type d
find . -name "*.md" -newer projects/site/index.html
find /var/log -name "*.log" -size +1M 2>/dev/null | head
```

| Condition | Meaning |
| --- | --- |
| `-name "*.html"` | Name matches the pattern (quote it, so the shell doesn't expand it first); `-iname` ignores case |
| `-type f` / `-type d` | Only files / only directories |
| `-size +1M` | Bigger than 1 MiB (`-size -10k` means smaller than 10 KiB) |
| `-mtime -7` | Modified within the last 7 days (`+30` means more than 30 days ago) |

`2>/dev/null` hides "Permission denied" messages from folders you can't read (redirection is explained in module 5).

## Archives with tar

`tar` packs many files into one archive, usually compressed with gzip (`.tar.gz`):

```bash
mkdir -p projects && echo "a" > projects/a.txt && echo "b" > projects/b.txt
tar -czf projects-backup.tar.gz projects
tar -tzf projects-backup.tar.gz
mkdir restore
tar -xzf projects-backup.tar.gz -C restore
ls restore/projects
```

| Option | Means |
| --- | --- |
| `-c` / `-x` / `-t` | Create / extract / list |
| `-z` | Use gzip compression |
| `-f file` | The archive file name (comes right before it) |
| `-C dir` | Extract into this directory |

Remember them as "**c**reate **z**ipped **f**ile" (`-czf`) and "e**x**tract **z**ipped **f**ile" (`-xzf`).

## Example: tidying the Downloads folder

```bash
cd ~/Downloads
touch invoice.pdf manual.pdf photo1.jpg photo2.jpg setup.deb
mkdir -p pdf images installers
mv *.pdf pdf/
mv *.jpg images/
mv *.deb installers/
ls -R
```

Five commands sort a folder that could hold hundreds of files.

## Try it

1. In your home directory, create `practice/a/b/c` with one command.
2. Create five files `day1.txt` … `day5.txt` in `practice` (hint: `touch practice/day{1..5}.txt`; the `{1..5}` is Bash's brace expansion).
3. Copy all of them into `practice/a`, then archive the whole `practice` folder as `practice.tar.gz`.
4. Use `find` to list every `.txt` file under `practice`.
5. Delete `practice/a/b` and everything in it.

## Summary

- `mkdir -p`, `touch`, `cp` (`-r` for directories), `mv` (move or rename), `rm` (`-r` for directories), `rmdir`.
- `cp` and `mv` overwrite silently; use `-i` to be asked. `rm` is permanent.
- Wildcards: `*` any characters, `?` one character, `[abc]` one of a set; check with `ls` before deleting.
- `find path -name … -type … -size … -mtime …` searches a tree.
- `tar -czf` creates, `tar -tzf` lists and `tar -xzf` extracts compressed archives.

## Key terms

- **Recursive:** Applying to a directory and everything inside it, often `-r`.
- **Wildcard (glob):** A pattern like `*.txt` that the shell expands into matching names.
- **find:** A command that searches a directory tree for files matching conditions.
- **Archive:** One file containing many files, such as a `.tar.gz`.
- **Overwrite:** Replacing an existing file's contents without keeping the old version.
