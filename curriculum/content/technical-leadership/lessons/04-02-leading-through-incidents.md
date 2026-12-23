---
title: Leading through incidents
module: 4
position: 2
minutes: 35
objectives:
  - Act as incident commander
  - Keep on-call sustainable
  - Run blameless reviews
skills: [engineering-delivery-leadership, team-leadership-mentoring]
sources:
  - title: "PagerDuty Incident Response documentation"
    url: https://response.pagerduty.com/
  - title: "Google SRE book: Managing incidents"
    url: https://sre.google/sre-book/managing-incidents/
  - title: "Etsy: Blameless postmortems and a just culture"
    url: https://www.etsy.com/codeascraft/blameless-postmortems
---

## Why this matters

During a major outage, the team's technical skill matters less than how it's coordinated: who's in charge, who talks to stakeholders, whether people work on the same hypothesis or trip over each other. Technical leaders are often the incident commander, and afterwards they shape whether the team learns or looks for someone to blame. They also own whether on-call is sustainable or burns people out.

## The incident commander

The **incident commander** (IC) coordinates; they don't debug. Their job:

- **Declare** the incident and its severity; open a channel or bridge; assign roles: **operations/technical lead** (directs investigation), **communications lead** (updates stakeholders and status page), **scribe** (timeline of actions and decisions).
- **Set priorities**: mitigate first (roll back, fail over, disable a feature), root cause later.
- **Keep the picture**: regular summaries ("Here's what we know, what we're trying, next update in 15 minutes").
- **Make decisions** when the team is stuck; ask for more help early (it's cheap to stand people down).
- **Protect the responders** from distractions (executives asking for updates go to the communications lead).
- **Hand over** clearly in long incidents and declare the end.

Calm, clear communication from the IC sets the tone for everyone.

## Sustainable on-call

On-call that wakes people every night drives good engineers away. Measure the load:

```python
import numpy as np

rng = np.random.default_rng(4)
weeks = 12
pages = rng.poisson(9, weeks)                         # pages per on-call week
night_share = 0.35                                    # share between 23:00 and 07:00
actionable_share = np.clip(rng.normal(0.45, 0.1, weeks), 0, 1)
for w in range(weeks):
    nights = rng.binomial(pages[w], night_share)
    flag = "  <- too many" if pages[w] > 7 or nights > 2 else ""
    print(f"week {w + 1:2}: {pages[w]:2} pages, {nights} at night, {actionable_share[w]:.0%} needed action{flag}")
print(f"\naverage {pages.mean():.1f} pages/week; ~{(1 - actionable_share.mean()):.0%} were noise that could be removed or auto-resolved")
```

```text
week  1: 12 pages, 4 at night, 36% needed action  <- too many
week  2: 15 pages, 7 at night, 19% needed action  <- too many
week  3: 13 pages, 2 at night, 42% needed action  <- too many
week  4:  8 pages, 5 at night, 58% needed action  <- too many
week  5: 14 pages, 6 at night, 34% needed action  <- too many
week  6:  9 pages, 2 at night, 57% needed action  <- too many
week  7: 11 pages, 4 at night, 55% needed action  <- too many
week  8:  6 pages, 3 at night, 44% needed action  <- too many
week  9: 10 pages, 4 at night, 45% needed action  <- too many
week 10:  9 pages, 5 at night, 46% needed action  <- too many
week 11: 12 pages, 4 at night, 36% needed action  <- too many
week 12: 10 pages, 3 at night, 42% needed action  <- too many

average 10.8 pages/week; ~57% were noise that could be removed or auto-resolved
```

Google's SRE guidance suggests at most a couple of incidents per on-call shift so each can be handled and followed up properly. Improve by: **deleting or tuning non-actionable alerts** (alert on symptoms users feel; networking course lesson 5.1), fixing the top recurring causes, automating remediation, having enough people in the rotation (often 6–8 for weekly shifts), compensating on-call fairly, giving time off after bad nights, and making sure the team that builds a service also feels its operational pain.

## Blameless reviews

After significant incidents, hold a **post-incident review**: a timeline, contributing factors (technical, process, organisational), what went well, what was lucky, and actions with owners. **Blameless** means assuming people acted reasonably given what they knew at the time; the question is "how did our system allow this?" not "who did it?". Blame leads people to hide information, which makes future incidents worse. Track actions to completion and share learnings across teams.

## Common mistakes

- **The most senior engineer debugging and coordinating at once.**
- **No communication**, so stakeholders interrupt responders.
- **Root-causing before mitigating.**
- **Accepting noisy pages** as part of the job.
- **Reviews that name and shame.**

## Try it

At 02:00 checkout errors spike to 40% after an evening deployment. You're incident commander. What are your first ten minutes?

Possible answer: declare a SEV1, open the incident channel and bridge, page the on-call engineers for checkout and payments; assign a technical lead (investigation), a communications lead (status page and support updates) and a scribe; first decision: roll back the evening deployment as the fastest likely mitigation while the technical lead checks dashboards and logs; post an update ("checkout errors at 40% since 01:50, rolling back the 22:00 release, next update 02:15"); watch the error rate after rollback; keep others away from the bridge unless asked; once stable, keep monitoring, schedule the review and stand people down.

## Summary

- The incident commander coordinates: declares severity, assigns roles (technical lead, communications, scribe), prioritises mitigation, communicates regularly and makes decisions.
- Keep on-call sustainable: measure pages and night interruptions, remove noise, fix recurring causes, staff and compensate rotations fairly.
- Run blameless reviews focused on systems and contributing factors, and track actions to completion.

## Key terms

- **Incident commander:** The coordinator of incident response.
- **Mitigation:** Reducing impact quickly, before fixing the root cause.
- **On-call rotation:** A schedule of engineers responsible for responding.
- **Actionable alert:** An alert that requires and allows human action.
- **Blameless postmortem:** A review that seeks system causes, not culprits.
