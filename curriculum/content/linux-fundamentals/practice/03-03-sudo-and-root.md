---
title: Set up a shared project folder
kind: lab
submit: text
points: 15
minutes: 45
---

## Task

On your own practice system (use sudo where needed), paste every command and its output.

1. Create two users, `alex` and `maria`, and a group `webteam`. Add both users to `webteam` without removing any of their other groups.
2. Create `/srv/website` owned by root and the group `webteam`, so that:
   - members of `webteam` can create, edit and delete files in it;
   - other users can list and read its files, but not change them;
   - new files created inside automatically belong to `webteam`.
3. Check the result with `ls -ld /srv/website` and explain each character of the permission string.
4. Create `/srv/website/secret.txt` that only its owner can read and write. Show its permissions in both symbolic and numeric form.
5. As `alex`, create a file in the folder (hint: `sudo -u alex touch /srv/website/alex.txt`), and check its group with `ls -l`.
6. Clean up: delete both users (and their home directories) and the group, and remove `/srv/website`.

## What to hand in

Your commands, their output, and the explanation for step 3.

## How it's graded

| Criterion | Points |
| --- | --- |
| Users and group created; -aG used | 3 |
| Folder ownership and 2775 permissions correct | 4 |
| Permission string explained character by character | 3 |
| Private file with 600 permissions | 2 |
| New file inherits the group (setgid works) | 2 |
| Clean-up done | 1 |
