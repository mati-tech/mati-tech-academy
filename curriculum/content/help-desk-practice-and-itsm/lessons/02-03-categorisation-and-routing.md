---
title: Categorisation and routing
module: 2
position: 3
minutes: 25
objectives:
  - Categorise tickets usefully
  - Route to the right team
  - Avoid ticket ping-pong
skills: [itsm-processes]
sources:
  - title: "Jira Service Management: request types and queues"
    url: https://support.atlassian.com/jira-service-management-cloud/
  - title: "GLPI documentation"
    url: https://glpi-user-documentation.readthedocs.io/
  - title: "iTop documentation"
    url: https://www.itophub.io/wiki/page
---

## Why this matters

Categories decide where tickets go and what reports show. Too few categories and you can't see that printing problems doubled; too many and agents pick randomly. Wrong routing creates **ticket ping-pong**: tickets bouncing between teams while the user waits.

## Designing categories

- Categorise by **service** (what the user experiences: "Email", "VPN", "1C:Accounting", "Printing") and optionally by **component** or **symptom**, not by internal team names (teams change).
- Keep it **shallow**: two or three levels, each with clear, non-overlapping options.
- Separate **type** (incident, request, question, complaint) from **category**.
- Record **opening category** (how it looked) and **closing category** (what it turned out to be): the difference shows where triage misjudges.
- Review categories quarterly; merge ones nobody uses, split ones that hide important trends.

## Routing

| Method | How |
|---|---|
| Manual triage | A dispatcher or Tier 1 agent assigns after diagnosis |
| Rules | Category, service, location or keywords map to a team or queue |
| Request types / forms | The portal asks structured questions that route automatically ("New access" → identity team, with approver) |
| Skills-based routing | Tickets go to agents with matching skills or languages |
| AI-assisted | Classifiers suggest category and team from the text; agents confirm |

A simple rules-based router, of the kind ITSM tools let you configure:

```python
import re

RULES = [   # (pattern in summary/description, category, team) — first match wins, ordered from specific to general
    (r"\bvpn\b|remote access", "Network / VPN", "Network team"),
    (r"1c|1с|accounting system", "Business apps / 1C", "1C support"),
    (r"outlook|mailbox|e-?mail", "Email", "Messaging team"),
    (r"printer|print|scan", "Printing", "Desktop support"),
    (r"password|locked out|unlock", "Accounts / password", "Service desk"),
    (r"access to|permission|share", "Access request", "Identity team"),
]

def route(text: str):
    t = text.lower()
    for pattern, category, team in RULES:
        if re.search(pattern, t):
            return category, team
    return "Unclassified", "Service desk triage"

for summary in ["VPN disconnects every 10 minutes", "Outlook asks for password again and again",
                "Need access to the Finance share", "1С не открывает базу бухгалтерии", "Laptop fan very loud"]:
    print(f"{summary:45} -> {route(summary)}")
```

```text
VPN disconnects every 10 minutes              -> ('Network / VPN', 'Network team')
Outlook asks for password again and again     -> ('Email', 'Messaging team')
Need access to the Finance share              -> ('Access request', 'Identity team')
1С не открывает базу бухгалтерии              -> ('Business apps / 1C', '1C support')
Laptop fan very loud                          -> ('Unclassified', 'Service desk triage')
```

Notice the order: "Outlook asks for password" goes to Messaging, not to password resets, because the email rule comes first. Rule order and testing matter, and every rule set needs a **fallback** to human triage.

## Avoiding ping-pong

- **Resolve or diagnose before escalating**: gather evidence (logs, screenshots, tests done) so the receiving team can act.
- **Escalate with a clear note**: what was found, what was tried, why this team.
- A team that rejects a ticket must say **where it should go and why**, or keep it; agree a rule like "the first assigned team owns the ticket until another team accepts it".
- Track **reassignment counts**; tickets with three or more reassignments deserve review.
- The service desk keeps **ownership of communication** with the user even when other teams work on the ticket.

## Common mistakes

- **Categories mirroring the org chart.**
- **"Other" as the most used category.**
- **Escalating without diagnosis notes.**
- **Teams bouncing tickets** without saying where they belong.
- **Never reviewing** categories and routing rules.

## Try it

Your reports show 30% of tickets in "Other" and an average of 2.4 reassignments per incident. Suggest three improvements.

Possible answer: analyse a sample of "Other" tickets and add or rename categories for the top recurring themes (and remove unused ones); add portal request types with forms for the most common requests so they route automatically; set an escalation standard (minimum diagnostic information, owning-team rule) and review tickets with three or more reassignments weekly with team leads to fix routing rules.

## Summary

- Categorise by service and symptom with a shallow, reviewed structure; record opening and closing categories.
- Route with triage, rules, request types, skills or AI suggestions, always with a fallback to humans.
- Prevent ping-pong with diagnosis before escalation, clear notes, ownership rules and reassignment tracking.

## Key terms

- **Categorisation:** Classifying tickets by service, component or symptom.
- **Routing:** Assigning tickets to the right team or queue.
- **Request type:** A portal form for a specific kind of request.
- **Ticket ping-pong:** Tickets bouncing between teams.
- **Reassignment count:** How many times a ticket changed teams.
