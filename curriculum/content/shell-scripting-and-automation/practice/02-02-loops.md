---
title: Organise a downloads folder
kind: homework
submit: text
points: 15
minutes: 75
---

## Task

Write `organise.sh DIR` that sorts the files directly inside DIR into subfolders by type:

- `images/` for jpg, jpeg, png, gif, webp;
- `documents/` for pdf, docx, xlsx, txt, md;
- `archives/` for zip, tar, gz, 7z;
- `other/` for everything else.

Requirements:

1. Match extensions case-insensitively (`Photo.JPG` is an image).
2. Never overwrite: if `images/photo.jpg` exists, name the new one `photo-1.jpg`, `photo-2.jpg`, and so on.
3. Leave subfolders and hidden files alone.
4. Print one line per moved file and a summary with counts per category at the end (use an associative array).
5. Add a dry-run option (`-n` as the first argument is enough here) that only prints what would happen.
6. Test it on a folder you create with at least 12 files, including names with spaces, upper-case extensions and a name collision.

## What to hand in

Your script, the commands that create your test folder, and the output of a dry run and a real run, plus `ls -R` afterwards.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct classification, case-insensitive | 4 |
| No overwriting, correct collision names | 4 |
| Subfolders and hidden files left alone; spaces handled | 3 |
| Summary with an associative array | 2 |
| Working dry run | 2 |
