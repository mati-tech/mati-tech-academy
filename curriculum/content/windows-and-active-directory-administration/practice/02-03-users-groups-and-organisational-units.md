---
title: Design and build a directory
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

For an organisation with two sites (choose: a school, a clinic or a small company) and at least four departments:

1. Draw the OU design (with Admin, users, computers, servers, groups, service accounts and Disabled) and explain each OU's purpose in terms of Group Policy or delegation.
2. Build it in your lab with PowerShell (a script, not clicks).
3. Create at least 12 users with full attributes (department, title, manager, UPN on a domain you'd own).
4. Create groups using AGDLP for two shared folders (read and modify each) and nest them correctly.
5. Delegate password reset and unlock on the user OUs to a help desk group, and prove that a help desk account can reset a password but can't add itself to Domain Admins.
6. Write commands that list: all members (recursive) of each permission group; users without a manager; disabled accounts.

## What to hand in

A link to your scripts and a text answer with your OU diagram, group design, the delegation test results and the output of step 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| OU design justified by Group Policy and delegation | 5 |
| Built with a script; users with complete attributes | 6 |
| Correct AGDLP group design and nesting | 6 |
| Delegation configured and tested | 5 |
| Reporting commands | 3 |
