---
title: Group Policy for a real office
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

In your lab domain, create and test these GPOs, each with one purpose, a clear name and a description:

1. **Workstation security:** lock the screen after 10 minutes, show a logon banner, and enable Windows Defender Firewall on all profiles.
2. **Drive maps:** map `S:` (shared) for everyone and `F:` (finance) only for the finance group, using Preferences with item-level targeting.
3. **USB storage:** block removable storage for all users except members of an IT group.
4. **Desktop background or browser home page** for one department only, using security filtering.
5. Demonstrate precedence: create a conflicting setting at domain and OU level and show which wins, then use Enforced and show the change.
6. Break one GPO on purpose (wrong OU or wrong half) and diagnose it with `gpresult /h` before fixing.
7. Back up all GPOs with PowerShell.

## What to hand in

A link to your GPO backup folder or a report (`Get-GPOReport -All -ReportType Html`), and a text answer with screenshots or excerpts of `gpresult` showing each GPO applying (and the broken one being diagnosed), plus your explanation of step 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Security GPO correct and applied to computers | 5 |
| Drive maps with correct targeting | 5 |
| USB policy with exception | 4 |
| Security filtering for one department | 3 |
| Precedence and Enforced explained from evidence | 4 |
| Troubleshooting with gpresult; backups | 4 |
