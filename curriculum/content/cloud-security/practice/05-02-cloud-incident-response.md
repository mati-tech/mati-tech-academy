---
title: Run a cloud incident exercise
kind: homework
submit: text
points: 20
minutes: 150
---

## Task

Work alone or with classmates, in a lab account you own.

1. Prepare: create an IR read-only role and a containment role, a forensics location (separate account or bucket), and a playbook for "leaked access key".
2. Simulate: create an IAM user with a key and use it (from a different machine or IP) to list buckets, create another user with a key, and launch a small instance; note the times.
3. Respond as if real: detect (from your alerts or logs), contain (deactivate keys, revoke sessions, isolate and snapshot the instance), investigate (build a timeline from CloudTrail including all persistence), eradicate and recover.
4. Write a blameless incident report: summary, timeline, impact, root cause and contributing factors, what worked, and action items with owners.

## What to hand in

The playbook, the timeline (with log evidence) and the incident report.

## How it's graded

| Criterion | Points |
| --- | --- |
| Preparation (roles, forensics location, playbook) | 4 |
| Correct, evidence-preserving containment | 5 |
| Complete timeline including persistence | 5 |
| Clear blameless report with useful actions | 6 |
