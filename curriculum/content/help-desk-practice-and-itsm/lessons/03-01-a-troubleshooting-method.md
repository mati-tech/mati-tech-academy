---
title: A troubleshooting method
module: 3
position: 1
minutes: 30
objectives:
  - Follow a structured troubleshooting process
  - Ask good diagnostic questions
  - Document findings
skills: [end-user-troubleshooting]
sources:
  - title: "CompTIA A+ troubleshooting methodology (exam objectives)"
    url: https://www.comptia.org/certifications/a
  - title: "Wikipedia: Troubleshooting"
    url: https://en.wikipedia.org/wiki/Troubleshooting
  - title: "Wikipedia: Five whys"
    url: https://en.wikipedia.org/wiki/Five_whys
---

## Why this matters

Experienced support staff aren't faster because they know every fix; they're faster because they follow a method that narrows down causes quickly and avoids random changes. A structured approach also makes your work explainable, repeatable and safe: you don't make things worse while trying to make them better.

## A six-step method

The CompTIA A+ methodology, widely used in support:

1. **Identify the problem**: gather information from the user, the ticket, logs and monitoring; reproduce it if possible; ask what changed; back up data before making changes when there's any risk.
2. **Establish a theory of probable cause**: start with the simple and likely ("Is it plugged in? Is the account locked?"); question the obvious; research knowledge bases and vendor docs.
3. **Test the theory**: confirm it; if wrong, form a new theory or escalate.
4. **Plan and implement the solution**: consider impact on the user and others; follow change procedures for anything beyond the user's device.
5. **Verify full functionality**: confirm with the user that everything works, and apply preventive measures if relevant.
6. **Document** findings, actions and outcomes in the ticket and knowledge base.

## Good diagnostic questions

| Ask | Why |
|---|---|
| What exactly happens? What did you expect? | Turns "it doesn't work" into a symptom |
| What's the exact error message? Can you send a screenshot? | Searchable, specific |
| When did it start? Did it ever work? | Time links to changes |
| What changed? (updates, new device, password change, moved desk) | Most faults follow a change |
| Is it only you, or colleagues too? Only this device, app or location? | Scope: user, device, site or service |
| Can you reproduce it? Does it happen every time? | Intermittent faults need different methods |
| What have you tried already? | Avoid repeating, spot side effects |

## Narrowing down

- **Scope first**: one user vs many points to device/account vs service.
- **Divide and conquer**: test layer by layer (power → hardware → OS → network → application → account) or halfway along a path (can the PC reach the gateway? DNS? the server?).
- **Compare** with a working example: another user, another browser, another network, a clean profile.
- **Change one thing at a time**, and undo changes that didn't help.
- **Check the simple things** without being condescending: "Let's check together that the cable is fully in; it happens to everyone."

## Example: "I can't open the intranet"

1. Identify: one user, since this morning; other sites open; colleagues fine; error "This site can't be reached: DNS_PROBE_FINISHED_NXDOMAIN".
2. Theory: DNS on this laptop (other users fine, other sites fine). Possibly a hosts-file entry or a VPN DNS setting.
3. Test: `nslookup intranet.company.local` fails on the laptop; works from a colleague's; the laptop uses the home router's DNS because the VPN client didn't connect after an update.
4. Implement: reconnect/repair the VPN client.
5. Verify: intranet opens; user confirms; check other internal sites.
6. Document: resolution and a knowledge article "Intranet DNS error after VPN client update" (and report the update issue as a possible problem).

## Root causes vs symptoms

Restoring service quickly (a reboot, a workaround) is right for incidents, but note when the same fix keeps being needed: that's a **problem** to investigate (lesson 4.2), using techniques like the **5 whys** ("Why did the disk fill? Logs grew. Why? Debug logging left on after an upgrade...").

## Common mistakes

- **Jumping to a fix** before understanding the symptom.
- **Changing many things at once**, so you don't know what helped (or broke).
- **Ignoring "what changed?"**
- **Not backing up** before risky actions (reinstalling, deleting profiles).
- **Skipping verification and documentation.**

## Try it

A user says printing doesn't work. List your first five questions or checks in order.

Possible answer: 1) Which printer and what happens (nothing, error message, paper jam, printing garbage)? 2) Can colleagues print to the same printer? 3) Can you print from another application or to another printer? 4) Has anything changed (new laptop, moved desk, Windows update, printer moved)? 5) Check the printer queue on the PC and the printer's display or status page; that scope (one user vs everyone; one app vs all) decides whether it's the driver/queue, the printer or the print server.

## Summary

- Follow a method: identify, theorise, test, implement, verify, document.
- Ask specific questions about symptoms, errors, timing, changes and scope.
- Narrow down by scope, layers and comparison, change one thing at a time, and flag recurring issues as problems.

## Key terms

- **Troubleshooting methodology:** A structured process for diagnosing and fixing faults.
- **Scope:** How widely a problem occurs (user, device, site, service).
- **Divide and conquer:** Testing halfway points to isolate faults.
- **Workaround:** A way to reduce or avoid an issue's impact without fixing its cause.
- **Five whys:** Asking "why" repeatedly to find a root cause.
