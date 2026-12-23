---
title: Continual improvement and careers
module: 6
position: 2
minutes: 25
objectives:
  - Improve services with feedback and data
  - Shift left and reduce ticket volume
  - Plan a career in IT service management
skills: [itsm-processes]
sources:
  - title: "ITIL 4: Continual improvement model (Wikipedia: ITIL)"
    url: https://en.wikipedia.org/wiki/ITIL
  - title: "CompTIA A+ certification"
    url: https://www.comptia.org/certifications/a
  - title: "HDI certifications"
    url: https://www.thinkhdi.com/
---

## Why this matters

A good service desk doesn't just handle today's tickets faster; it makes tomorrow's tickets unnecessary. Continual improvement turns ticket data, user feedback and agent ideas into fewer incidents, better self-service and happier users. It's also how support professionals grow: from answering calls to designing services.

## The continual improvement model (ITIL 4)

1. **What is the vision?** (for example, "staff are rarely blocked by IT and can fix simple things themselves")
2. **Where are we now?** (baseline metrics: password resets are 18% of tickets; FCR 58%)
3. **Where do we want to be?** (measurable targets: resets under 5% of tickets in 3 months)
4. **How do we get there?** (self-service reset with MFA, communication campaign)
5. **Take action** (iteratively)
6. **Did we get there?** (measure)
7. **How do we keep the momentum?** (share results, pick the next improvement)

Keep a **continual improvement register** of ideas with value, effort, owner and status.

## Shift left and demand reduction

```python
import pandas as pd

monthly = pd.DataFrame({
    "category": ["Password reset", "VPN connection", "Software install", "Printing", "Access request", "Email", "Other"],
    "tickets": [410, 260, 230, 180, 170, 140, 610],
    "avg_minutes": [9, 22, 15, 18, 12, 14, 25],
    "fix_idea": ["Self-service reset with MFA", "Auto-update VPN client + KB", "Self-service software centre", "Replace 2 old printers + KB",
                 "Catalogue form with auto-approval routing", "KB articles + mailbox quota alerts", "Review and recategorise"],
    "expected_reduction": [0.8, 0.4, 0.7, 0.5, 0.3, 0.3, 0.0],
})
monthly["hours_now"] = monthly["tickets"] * monthly["avg_minutes"] / 60
monthly["hours_saved"] = (monthly["hours_now"] * monthly["expected_reduction"]).round(0)
plan = monthly.sort_values("hours_saved", ascending=False)
print(plan[["category", "tickets", "hours_now", "hours_saved", "fix_idea"]].round(0).to_string(index=False))
print(f"\ntotal desk time: {monthly['hours_now'].sum():.0f} h/month; potential saving: {monthly['hours_saved'].sum():.0f} h/month "
      f"({monthly['hours_saved'].sum() / monthly['hours_now'].sum():.0%})")
```

```text
        category  tickets  hours_now  hours_saved                                  fix_idea
  Password reset      410       62.0         49.0               Self-service reset with MFA
Software install      230       58.0         40.0              Self-service software centre
  VPN connection      260       95.0         38.0               Auto-update VPN client + KB
        Printing      180       54.0         27.0               Replace 2 old printers + KB
  Access request      170       34.0         10.0 Catalogue form with auto-approval routing
           Email      140       33.0         10.0        KB articles + mailbox quota alerts
           Other      610      254.0          0.0                   Review and recategorise

total desk time: 589 h/month; potential saving: 174 h/month (30%)
```

(The expected reductions are assumptions to discuss and validate.) Prioritising by hours saved, not ticket counts alone, shows where to start. Also note that "Other" is the largest category: fixing categorisation (lesson 2.3) is itself an improvement.

## Listening to users and agents

- Survey comments, complaint analysis, "voice of the customer" sessions with departments.
- Agents see problems first: run short retrospectives, reward improvement ideas, involve them in knowledge and automation.
- Watch **experience**, not only SLAs: users can be unhappy even when every SLA is met ("watermelon SLAs": green outside, red inside).

## Careers in IT service management

| Path | Roles | Useful certifications |
|---|---|---|
| Support | Service desk agent → senior agent / Tier 2 → desktop/field engineer | CompTIA A+, Microsoft (MD-102 Endpoint Administrator), Apple ACSP |
| Infrastructure | System administrator, network administrator, cloud engineer | CompTIA Network+, Linux, cloud certifications |
| Service management | Team lead, incident/problem/change manager, service owner, ITSM tool administrator | ITIL 4 Foundation and Managing Professional, HDI |
| Security | SOC analyst, IAM administrator | CompTIA Security+ |
| Customer-facing | Customer success, technical account manager | Vendor certifications |

Courses here that follow naturally: Managing Devices and Endpoints, Windows and Active Directory Administration, Network Services and Troubleshooting, Identity and Access Management, Security Operations and Incident Response.

## Common mistakes

- **Improving without a baseline**, so nobody knows if it worked.
- **Big transformation programmes** instead of small, measured steps.
- **Ignoring agents' ideas.**
- **"Watermelon" reporting**: green SLAs, unhappy users.
- **Waiting for permission** to fix small things.

## Try it

Pick one improvement from the table and plan it with the continual improvement model.

Possible answer: password resets. Vision: staff unlock themselves in minutes. Now: 410 tickets/month, about 62 desk hours. Target: under 80 reset tickets/month within 3 months. Action: enable self-service password reset with MFA in Entra ID/AD, register users' MFA methods during a campaign, add portal and login-screen links, update the phone greeting. Measure monthly reset tickets, self-service success rate and lockouts; share results and pick the next item (software centre).

## Summary

- Continual improvement follows the vision → baseline → target → plan → act → measure → sustain cycle, tracked in a register.
- Shift left and demand reduction prioritised by time saved remove whole categories of tickets.
- Listen to users and agents, avoid watermelon SLAs, and grow along support, infrastructure, service management or security paths.

## Key terms

- **Continual improvement register:** A list of improvement ideas with value, effort and status.
- **Baseline:** Current measured performance before a change.
- **Demand reduction:** Preventing tickets from arising.
- **Watermelon SLA:** Green metrics hiding a poor experience.
- **Career path:** A sequence of roles and skills.
