---
title: Knowledge management
module: 5
position: 1
minutes: 30
objectives:
  - Write useful knowledge articles
  - Apply Knowledge-Centred Service
  - Enable self-service
skills: [service-desk-operations]
sources:
  - title: "Consortium for Service Innovation: KCS"
    url: https://www.serviceinnovation.org/kcs/
  - title: "Nielsen Norman Group: How users read on the web"
    url: https://www.nngroup.com/articles/how-users-read-on-the-web/
  - title: "Atlassian: Knowledge management"
    url: https://www.atlassian.com/itsm/knowledge-management
---

## Why this matters

Every solved ticket teaches something. Without knowledge management, that lesson stays in one agent's head: the next agent investigates from scratch, answers differ, and users can't help themselves. A good knowledge base makes answers fast and consistent, onboards new agents quickly and powers self-service portals and chatbots.

## What makes a good article

```text
Title:    Outlook keeps asking for a password (Windows, Microsoft 365)
Applies to: Windows 10/11, Outlook for Microsoft 365, company accounts
Symptoms: A sign-in window appears every few minutes; mail stops syncing; error "Need password".
Cause:    An old password or token saved in Windows Credential Manager after a password change.
Resolution:
  1. Close Outlook.
  2. Open Credential Manager (press Windows, type "Credential Manager").
  3. Under Windows Credentials, remove entries starting with "MicrosoftOffice16_Data".
  4. Start Outlook and sign in with your current password and MFA.
  Expected: Outlook shows "Connected to: Microsoft Exchange" in the status bar.
If this doesn't help: contact the service desk with a screenshot of the prompt. (Agents: check sign-in logs for conditional access failures.)
Keywords: password prompt, credentials, Outlook loop, авторизация Outlook
Owner: Messaging team · Last reviewed: 2026-12-10 · Article KB-0142
```

Principles: **title in the user's words** (symptom, not internal jargon), clear **scope** ("applies to"), **numbered steps** with expected results, a **cause** for agents, an **escalation path**, **keywords** including other languages and common misspellings, an **owner** and review date. Separate internal articles (with admin steps) from public ones.

## Knowledge-Centred Service (KCS)

KCS, from the Consortium for Service Innovation, makes knowledge part of solving tickets rather than a separate documentation project:

1. **Capture** in the user's context while working the ticket.
2. **Structure** with a simple template.
3. **Reuse**: search first; link the article to the ticket.
4. **Improve**: anyone who uses an article fixes or flags it ("flag it or fix it").
5. Over time, **evolve** content based on reuse data, and **publish** proven articles to self-service.

Search first, and if nothing fits, write it; an article used 50 times saves hours. Track **article reuse**, **link rate** (tickets linked to articles) and **self-service success**.

## Self-service

- A **portal** with search, popular articles, request forms and ticket status.
- **Self-service actions**: password reset with MFA, software installation from a catalogue, access requests with approvals.
- **Chatbots and AI assistants** answering from the knowledge base and creating tickets when needed; quality depends entirely on the articles behind them, and answers should cite articles and hand over to humans easily.
- Measure **deflection** carefully: a user who gave up isn't a success.

## Common mistakes

- **Articles nobody can find** (jargon titles, no keywords).
- **Outdated articles** without owners or review dates.
- **Knowledge written only by a few "experts"**, creating bottlenecks.
- **Walls of text** without steps.
- **Chatbots launched on a poor knowledge base.**

## Try it

Turn this ticket resolution into an article title and symptom line: "user's 1C gave 'Ошибка соединения с сервером 1С:Предприятия' after VPN reconnect; restarted 1C after VPN fully connected, works."

Possible answer: Title: "1C shows 'Ошибка соединения с сервером 1С:Предприятия' when working from home". Symptoms: "After connecting to VPN, 1C shows a server connection error; other internet sites work." Resolution: wait until the VPN client shows "Connected", then close and reopen 1C; keywords: 1С, connection error, VPN, удалённо.

## Summary

- Good articles use the user's words, clear scope, numbered steps with expected results, cause, escalation, keywords, owner and review date.
- KCS builds knowledge while solving tickets: capture, structure, reuse, improve, then publish.
- Self-service portals, automation and chatbots depend on good knowledge and honest measurement.

## Key terms

- **Knowledge base:** A searchable collection of articles.
- **KCS:** Knowledge-Centred Service methodology.
- **Article reuse / link rate:** How often articles are used / linked to tickets.
- **Self-service:** Users solving issues or requesting services themselves.
- **Deflection:** Contacts avoided thanks to self-service.
