---
title: Roles, accountability and security culture
module: 3
position: 2
minutes: 35
objectives:
  - Define security roles and RACI
  - Run effective awareness programmes
  - Build a reporting culture
skills: [security-governance-policy]
sources:
  - title: "NIST SP 800-50 Rev. 1: Building a cybersecurity and privacy learning program"
    url: https://csrc.nist.gov/pubs/sp/800/50/r1/final
  - title: "Verizon Data Breach Investigations Report"
    url: https://www.verizon.com/business/resources/reports/dbir/
  - title: "UK NCSC: Cyber security culture principles"
    url: https://www.ncsc.gov.uk/collection/cyber-security-culture-principles
---

## Why this matters

Verizon's Data Breach Investigations Reports have for years found a human element (errors, stolen credentials, social engineering, misuse) in the majority of breaches. Technology can't fix that alone. People need to know what's expected of them, have the authority and time to do it, and feel safe reporting mistakes. Clear **roles** make responsibilities explicit; a healthy **culture** makes people part of the defence instead of the weakest link.

## RACI for security

A **RACI** matrix says who is Responsible (does the work), Accountable (owns the outcome; exactly one), Consulted and Informed, for each activity:

```python
activities = {
    "Approve security policy":           {"Board": "A", "CEO": "R", "CISO": "C", "IT": "I", "HR": "I", "Managers": "I"},
    "Maintain risk register":            {"CISO": "A", "GRC team": "R", "Managers": "C", "CEO": "I"},
    "Grant and review access":           {"Managers": "A", "IT": "R", "CISO": "C", "HR": "C"},
    "Joiner-mover-leaver process":       {"HR": "A", "IT": "R", "Managers": "R", "CISO": "C"},
    "Patch servers":                     {"IT": "A", "Ops team": "R", "CISO": "I"},
    "Security awareness training":       {"CISO": "A", "GRC team": "R", "HR": "C", "Managers": "I"},
    "Respond to incidents":              {"CISO": "A", "SOC": "R", "IT": "R", "Legal": "C", "CEO": "I"},
    "Notify regulator of a data breach": {"CEO": "A", "DPO": "R", "Legal": "R", "CISO": "C"},
    "Backups and restore tests":         {"Ops team": "R", "CISO": "C"},
}
for act, roles in activities.items():
    a = [r for r, v in roles.items() if v == "A"]
    r = [x for x, v in roles.items() if v == "R"]
    problem = "" if len(a) == 1 and r else (" <- no single Accountable" if len(a) != 1 else " <- nobody Responsible")
    print(f"{act:36} A: {', '.join(a) or '-':9} R: {', '.join(r) or '-'}{problem}")
```

```text
Approve security policy              A: Board     R: CEO
Maintain risk register               A: CISO      R: GRC team
Grant and review access              A: Managers  R: IT
Joiner-mover-leaver process          A: HR        R: IT, Managers
Patch servers                        A: IT        R: Ops team
Security awareness training          A: CISO      R: GRC team
Respond to incidents                 A: CISO      R: SOC, IT
Notify regulator of a data breach    A: CEO       R: DPO, Legal
Backups and restore tests            A: -         R: Ops team <- no single Accountable
```

The check found the classic gap: backups have people doing them but no one accountable, so nobody notices when restore tests stop. Every important activity needs exactly one accountable role.

## Awareness that changes behaviour

Annual slide decks with a quiz don't change much. Effective programmes are:

- **Role-based**: developers learn secure coding, finance staff learn payment fraud (business email compromise, fake invoice changes), administrators learn privileged access hygiene, executives learn targeted attacks.
- **Frequent and short**: monthly 5-minute modules, newsletters with real local examples.
- **Practical**: phishing simulations followed by immediate, friendly teaching moments (not shaming); exercises like "spot the fake supplier email".
- **Easy to act on**: a one-click "report phishing" button, a clear number to call.
- **Measured** by behaviour: reporting rate and time to report matter more than click rate alone.

## A reporting culture

People will make mistakes; the question is whether they report them in 5 minutes or hide them for 5 weeks. Leaders build this by:

- **Thanking reporters**, including those who clicked and then reported.
- **Just culture**: distinguish honest mistakes (learn), at-risk behaviour (coach) and reckless behaviour (consequences).
- **Visible leadership**: executives complete training and follow the same rules.
- **Security champions** in each team who answer questions and bring local knowledge.
- **Making secure the easy way**: SSO, password managers and good defaults reduce the need for heroics.

## Common mistakes

- **Accountability shared by everyone**, meaning no one.
- **Security responsibilities without authority or time.**
- **Punishing people for failing phishing tests**, which suppresses reporting.
- **Generic training** unrelated to people's jobs.
- **Measuring only completion rates.**

## Try it

The finance department paid a fake invoice after an email that looked like it came from a long-standing supplier announcing new bank details. Design a response for people and processes.

Possible answer: treat it as an incident (try to recall the payment through the bank, report to police, check the mailbox for compromise or a look-alike domain); don't blame the clerk publicly. Process fixes: any change of supplier bank details must be verified by calling a known number from the supplier record (not from the email), with dual approval for payments above a threshold. Training: short targeted sessions for finance on business email compromise with this real (anonymised) example; add external-email warning banners and DMARC checks; thank and encourage early reporting.

## Summary

- Use RACI with exactly one Accountable per activity; give responsible people authority and time.
- Awareness should be role-based, frequent, practical and measured by behaviour, especially reporting.
- Build a reporting culture with gratitude, just-culture principles, visible leadership, champions and secure-by-default tools.

## Key terms

- **RACI:** Responsible, Accountable, Consulted, Informed.
- **Security awareness:** Activities that build secure behaviour.
- **Phishing simulation:** A controlled fake phishing exercise.
- **Just culture:** Responding to errors according to their nature, not just outcomes.
- **Security champion:** A team member who promotes security locally.
- **Business email compromise:** Fraud using fake or hijacked business email.
