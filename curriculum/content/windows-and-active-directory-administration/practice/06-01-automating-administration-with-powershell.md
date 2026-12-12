---
title: Joiners and leavers automation
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Build a small PowerShell module `StaffAdmin` for your lab domain:

1. `New-StaffAccount`: creates users from a CSV (name, department, title, site, manager) in the right OU with groups mapped by department, a UPN and an initial passphrase; supports `-WhatIf`; skips existing users; logs every action.
2. `Set-StaffRole`: for a mover, removes old department groups, adds the new ones, updates title and department, and logs the before and after.
3. `Disable-StaffAccount`: for a leaver, records group memberships, removes them, disables the account, sets a description with date and operator, and moves it to the Disabled OU.
4. `Get-StaleAccountReport`: lists enabled users who haven't signed in for N days and exports a CSV.
5. Comment-based help for each function, a module manifest, and a clean `Invoke-ScriptAnalyzer` result.
6. Schedule the stale-account report weekly as a gMSA.

## What to hand in

A link to a Git repository with the module and a sample CSV (no real people's data), and a text answer with: a `-WhatIf` run, a real run with the log, a mover and a leaver example, the analyser result, and the scheduled task definition.

## How it's graded

| Criterion | Points |
| --- | --- |
| Onboarding function: correct, idempotent, -WhatIf, logging | 7 |
| Mover function removes and adds access correctly | 4 |
| Leaver function complete and recorded | 5 |
| Stale account report | 3 |
| Help, manifest and clean analyser output | 3 |
| Scheduled as a gMSA | 3 |
