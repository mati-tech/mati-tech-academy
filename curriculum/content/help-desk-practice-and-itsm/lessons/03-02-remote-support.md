---
title: Remote support
module: 3
position: 2
minutes: 25
objectives:
  - Use remote support tools safely
  - Get consent and protect privacy
  - Support users who aren't technical
skills: [end-user-troubleshooting]
sources:
  - title: "Microsoft: Quick Assist"
    url: https://learn.microsoft.com/en-us/windows/client-management/client-tools/quick-assist
  - title: "CISA: Remote monitoring and management software misuse advisory"
    url: https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-025a
  - title: "Microsoft: Intune remote actions"
    url: https://learn.microsoft.com/en-us/intune/intune-service/remote-actions/device-management
---

## Why this matters

Most support today happens remotely: hybrid workers, branches in other cities, laptops on hotel Wi-Fi. Remote tools let you see and control a user's screen, run commands and fix problems in minutes. They're also powerful attack tools: criminals pose as "IT support" to get people to install remote access software. Using them safely and respectfully protects users and the organisation.

## Kinds of remote tools

| Tool type | Examples | Use |
|---|---|---|
| Attended screen sharing/control | Microsoft Quick Assist, TeamViewer, AnyDesk, RustDesk, Chrome Remote Desktop, RMS-type tools | Helping a user who is present |
| Unattended access via management agents | Microsoft Intune remote actions, ConfigMgr, RMM tools (NinjaOne, ConnectWise), Ansible | Maintenance, scripts, fixes without the user |
| Remote shell/admin | PowerShell Remoting, SSH, RDP (to servers, through a gateway) | Admin work |
| Device management actions | Remote lock, wipe, restart, sync policies | Lost devices, policy refresh |

Organisations should approve a **small set of tools**, block others (unapproved remote tools are a common malware persistence method, as CISA warns), and log all sessions.

## Consent, privacy and safety

- **Ask permission** before connecting, explain what you'll do, and let the user watch; disconnect when done.
- Ask the user to **close private documents and messages**; don't browse files unrelated to the issue.
- **Never ask for passwords** to be told to you; have the user type them, or use admin tools.
- **Verify identity** before supporting (lesson 6.1), especially for unsolicited requests.
- Follow policy for **unattended access** (maintenance windows, notifications) and data protection rules (screenshots, recordings).
- Users should know the desk **never cold-calls asking them to install software**, which helps them refuse scammers.

## Helping non-technical users

- Use their words and describe what they see ("the blue icon with a white W at the bottom of the screen").
- Give one step at a time; wait for confirmation.
- Use screen sharing early rather than lengthy verbal descriptions.
- Offer short videos or illustrated articles for self-service later.
- Be patient; remember the user is the expert in their work, not in computers.

## A quick remote session checklist

1. Verify the user and confirm the ticket.
2. Explain the tool, get consent, connect.
3. Diagnose with the user watching; narrate key steps.
4. Fix; if a restart is needed, tell them and reconnect afterwards.
5. Verify with the user; remove any temporary tools or access.
6. Disconnect, update the ticket, note the session ID.

## Common mistakes

- **Connecting without consent** or staying connected after finishing.
- **Asking users to say their password.**
- **Unapproved remote tools** installed "just this once".
- **Browsing private files.**
- **Long verbal instructions** instead of sharing the screen.

## Try it

A user receives a call from "IT support" asking them to install AnyDesk to fix "a virus". They contact the service desk. What do you say and do?

Possible answer: tell them not to install anything or share codes, and to hang up; explain the real service desk never cold-calls asking to install software; check whether they already installed it or gave access (if yes, disconnect the device from the network and escalate to security as an incident, lesson 6.1); record the phone number and details; and notify security so other staff can be warned.

## Summary

- Remote tools range from attended screen sharing to unattended management agents; use only approved, logged tools.
- Get consent, protect privacy, never collect passwords and verify identity first.
- Help non-technical users step by step with screen sharing and clear language.

## Key terms

- **Attended / unattended access:** Remote help with / without the user present.
- **RMM:** Remote monitoring and management software.
- **Consent:** The user's agreement before remote access.
- **Session log:** A record of who connected, when and what was done.
- **Tech support scam:** Fraud where criminals pose as IT support.
