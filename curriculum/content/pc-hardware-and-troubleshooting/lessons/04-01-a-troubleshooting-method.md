---
title: A troubleshooting method
module: 4
position: 1
minutes: 25
objectives:
  - Apply a six-step troubleshooting methodology
  - Gather information by questioning users and reproducing problems
  - Document problems, fixes and lessons learned
skills: [hardware-troubleshooting, desktop-support]
sources:
  - title: "CompTIA A+ Core 2 (220-1202) exam objectives: troubleshooting methodology"
    url: https://www.comptia.org/certifications/a
  - title: "Microsoft Support: Troubleshoot problems in Windows"
    url: https://support.microsoft.com/en-us/windows/run-a-troubleshooter-in-get-help-4e2c3b5e-7b8a-4b35-a1b0-25d3f3e58e93
---

## Why this matters

Beginners troubleshoot by guessing: reinstall the driver, restart, replace the part, hope. Experienced technicians follow a method, which is faster, avoids making things worse and produces notes so the next person (or you, in six months) fixes it in minutes.

## The six steps

The method used in CompTIA A+ and most help desks:

1. **Identify the problem.** Ask the user what happened, what changed recently (updates, new software, moved desk), when it started, error messages (ask for a photo). Reproduce it yourself. Check logs. **Back up data** before making changes.
2. **Establish a theory of probable cause.** Start with the simple and obvious ("question the obvious": is it plugged in, is the monitor on the right input?). Research symptoms and error codes in vendor knowledge bases.
3. **Test the theory.** If confirmed, plan the fix. If not, form a new theory or **escalate**.
4. **Establish a plan of action and implement it.** Consider the impact (business hours, other users), follow change procedures, have a rollback plan.
5. **Verify full system functionality** and, if possible, put preventive measures in place (update, replace a failing part, train the user).
6. **Document findings, actions and outcomes** in the ticket.

## Techniques that save time

- **Change one thing at a time**, then test; otherwise you won't know what fixed it.
- **Swap with known-good parts** (cable, charger, RAM stick, monitor) to isolate the faulty one.
- **Divide and conquer:** remove everything non-essential (minimum boot: CPU, one RAM stick, graphics, PSU) and add parts back.
- **Compare with a working system:** a colleague's PC with the same setup.
- **Check the scope:** one user, one floor or everyone? Many users at once points to a shared system (network, server, an update), not individual PCs.
- **Read the error message carefully**; search the exact text and codes (Windows stop codes, Event IDs).

## Tools

| Tool | For |
| --- | --- |
| **Event Viewer** (`eventvwr.msc`) | System and application errors with times |
| **Reliability Monitor** (`perfmon /rel`) | Timeline of crashes, updates and installs |
| **Task Manager, Resource Monitor** | CPU, memory, disk, network usage by process |
| **Device Manager** | Hardware and driver status |
| **Multimeter, PSU tester, POST card, loopback plugs, cable tester** | Hardware measurement |
| **Vendor diagnostics** (Dell SupportAssist, Lenovo Diagnostics, HP UEFI diagnostics) | Built-in hardware tests at boot |

## Talking to users

Listen without interrupting, avoid jargon, don't blame ("what did you do?" → "what were you doing when it happened?"), set expectations about time, and confirm with them that it's fixed before closing the ticket.

## Common mistakes

- **Skipping step 1** and fixing the wrong problem.
- **Changing several things at once.**
- **Not backing up** before risky steps.
- **Closing tickets without notes** like "fixed".

## Try it

Write the six steps for this ticket: "My PC has become very slow since yesterday."

Possible answer: 1. Ask what changed yesterday (update, new software), when it's slow (startup, specific apps), reproduce; check Task Manager and Reliability Monitor. 2. Theories: a new startup program, Windows Update running, full disk, malware, failing disk. 3. Task Manager shows the disk at 100% from a newly installed backup tool; confirmed. 4. Plan: with the user's agreement, change its schedule or remove it, during a convenient time. 5. Verify the PC is fast after restart; check disk health (SMART) as prevention. 6. Document cause, fix and the user's software install in the ticket.

## Summary

- Identify, theorise, test, plan and implement, verify, document.
- Change one thing at a time, use known-good parts, divide and conquer, check scope.
- Use Event Viewer, Reliability Monitor, Task Manager and vendor diagnostics; communicate clearly with users.

## Key terms

- **Theory of probable cause:** Your best explanation of a problem, to be tested.
- **Escalation:** Passing a problem to a more specialised team.
- **Known-good part:** A component confirmed to work, used for swapping tests.
- **Reliability Monitor:** A Windows timeline of system events and failures.
