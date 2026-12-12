---
title: A server health report in PowerShell
kind: homework
submit: [link, text]
points: 15
minutes: 90
---

## Task

In your lab (or on your own Windows computer), write a script `Get-ServerReport.ps1` that, for one or more computer names given as a parameter:

1. Shows the OS name, version and last boot time (`Get-CimInstance Win32_OperatingSystem`).
2. Shows free space in GB and percent per fixed volume, and warns if any is below 15%.
3. Lists automatic services that aren't running.
4. Shows the 5 processes using the most memory, in MB.
5. Exports everything to a CSV or HTML file named with the date (`ConvertTo-Html` is fine).

Use objects and the pipeline (no text parsing), and `Format-*` only for screen output.

## What to hand in

A link to your script (a Git repository or gist) and a text answer with the output for at least two computers (or your computer twice if you have no lab yet) and a sentence on one problem it found or could find.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct data gathered with CIM and cmdlets | 5 |
| Pipeline used with objects, computed properties | 4 |
| Warnings and export work | 3 |
| Parameter for computer names; readable code | 3 |
