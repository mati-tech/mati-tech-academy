---
title: Customer communication
module: 1
position: 3
minutes: 30
objectives:
  - Communicate clearly by phone, chat and email
  - Handle difficult conversations
  - Write good ticket updates
skills: [service-desk-operations]
sources:
  - title: "HDI: Customer service skills resources"
    url: https://www.thinkhdi.com/
  - title: "Plain Language Guidelines (plainlanguage.gov)"
    url: https://www.plainlanguage.gov/guidelines/
  - title: "Nielsen Norman Group: Tone of voice"
    url: https://www.nngroup.com/articles/tone-of-voice-dimensions/
---

## Why this matters

Users contact the service desk when something is blocking their work, often stressed or frustrated. Technical skill solves the problem; communication decides whether they trust IT, give you the information you need and feel their time was respected. Most complaints about service desks are about communication, not technology.

## The structure of a good contact

1. **Greet and identify**: name, team, and verify the user (lesson 6.1).
2. **Listen** without interrupting; let them describe the problem in their words.
3. **Clarify** with questions: what, when, what changed, who else is affected, error messages.
4. **Summarise** back: "So since this morning, Outlook asks for your password every few minutes, and colleagues in your office see the same. Is that right?"
5. **Set expectations**: what you'll do, how long it may take, what they can do meanwhile.
6. **Resolve or route**, explaining next steps and the ticket number.
7. **Confirm and close**: check the fix works for them; thank them.

## Channels

| Channel | Good practice |
|---|---|
| Phone | Smile (it's audible), name yourself, avoid jargon, explain silences ("I'm checking your account now"), never leave someone on hold without telling them |
| Chat | Respond quickly, short messages, one question at a time, confirm before closing; handle several chats only if quality holds |
| Email / ticket portal | Clear subject, greeting, short paragraphs or numbered steps, what you need from them, the next update time |
| Walk-up / on-site | Respect their workspace and data, explain what you're doing, tidy up |

## Plain language

Write and speak for the person, not for IT colleagues:

- "I've reset your password; you'll be asked to choose a new one when you sign in" instead of "PW reset, force change at next logon set".
- Avoid blame and jargon ("PEBKAC", "user error").
- Give **numbered steps** for instructions and say what they should see after each.
- Confirm understanding rather than asking "Do you understand?" ("Could you tell me what you see now?").

## Difficult conversations

- **Acknowledge feelings and impact** ("I understand the deadline is today and this is stopping you"), without arguing or taking it personally.
- **Focus on what you can do** now and next.
- **Don't over-promise** ("I'll have it fixed in five minutes"); give honest estimates and update before they expire.
- **Escalate** when needed: to a supervisor for complaints, or a higher priority if business impact is high.
- **Abusive behaviour**: follow your organisation's policy; you may end a call after a warning.

## Ticket updates

Tickets are read by users, colleagues on the next shift and auditors. A good update says what was done, what was found, what's next, and when the next update is due:

```text
Bad:  "checked, escalated"
Good: "Checked Anna's mailbox: it's at 49.8 of 50 GB, which stops syncing.
       Archived 2023 items with her consent (now 31 GB); Outlook syncs again.
       Anna confirmed new mail arrives. Raised request REQ-4412 to enable auto-archiving.
       Resolving; will close in 3 working days unless Anna reports a problem."
```

Separate **internal notes** (technical details for IT) from **public replies** (what the user sees), and never paste passwords or sensitive data into tickets.

## Common mistakes

- **Jargon and blame** in conversations and replies.
- **Silence**: no updates while the user waits.
- **Closing without confirmation.**
- **Promises you can't keep.**
- **Cryptic ticket notes** that the next agent can't use.

## Try it

Rewrite this reply: "Ur issue is caused by cached creds. Clear them in cred manager and retry. Closing ticket."

Possible answer: "Hello Ivan, thanks for the details. The sign-in problem is caused by an old saved password on your computer. To fix it: 1) Press Windows, type 'Credential Manager' and open it. 2) Choose 'Windows Credentials'. 3) Find entries starting with 'MicrosoftOffice' and select Remove. 4) Restart Outlook and sign in with your current password. If Outlook still asks for your password, reply here and I'll call you to help. I'll keep this ticket open until you confirm it works. Best regards, Leila, Service Desk."

## Summary

- Follow a clear contact structure: greet and verify, listen, clarify, summarise, set expectations, resolve or route, confirm.
- Adapt to each channel and use plain language with numbered steps.
- Handle difficult conversations with empathy and honesty, and write ticket updates others can act on.

## Key terms

- **Active listening:** Paying full attention and confirming understanding.
- **Expectation setting:** Telling users what will happen and when.
- **Plain language:** Clear, jargon-free communication.
- **Internal note / public reply:** Ticket comments for IT staff / for the user.
- **First contact resolution:** Resolving the issue during the first interaction.
