---
title: Harden your domain
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

1. Run **PingCastle** (or Purple Knight) against your lab domain and save the report. Note your score and the top five findings.
2. Create a tier model: tier-0, tier-1 and tier-2 admin accounts for yourself, groups for each tier, and a GPO that denies tier-0 accounts logon on workstations and member servers. Test it.
3. Deploy **Windows LAPS** to the workstation OU, store passwords in AD, give only a help desk group read access, and retrieve one password with `Get-LapsADPassword`.
4. Create a **gMSA** and run a Windows service or scheduled task with it.
5. Add your tier-0 admin account to **Protected Users** and show one effect (for example NTLM sign-in fails, or no cached credentials).
6. Fix at least three other findings from step 1, run the assessment again and compare.

## What to hand in

A text answer with the before and after scores, the top findings and what you did about each, evidence for steps 2–5 (commands and output or screenshots), and one paragraph on which change would most reduce the risk of ransomware in a real organisation, and why.

## How it's graded

| Criterion | Points |
| --- | --- |
| Assessment run and findings understood | 4 |
| Tier model with enforced logon restrictions | 6 |
| Windows LAPS deployed with restricted access | 5 |
| gMSA in use | 4 |
| Protected Users and further fixes, with re-assessment | 4 |
| Risk reflection | 2 |
