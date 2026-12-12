---
title: Build cloud detections
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

In your lab account (only accounts you own):

1. Enable an organisation or account trail in all regions with data events for one sensitive bucket, delivered to a protected bucket; enable managed threat detection.
2. Write at least five detections (EventBridge rules, CloudWatch metric filters, Sentinel/SecOps rules, or Python over exported logs like the lesson's example) for: root or admin sign-in without MFA, logging tampering, access key creation for another user, activity in unapproved regions, snapshot or bucket sharing outside the account.
3. Route alerts to a real channel (email, chat or SMS).
4. Simulate each behaviour safely (for example with Stratus Red Team techniques or manual actions in your lab) and show the alerts arriving, with times.
5. Generate a sample GuardDuty/Defender finding (most services offer sample findings) and write a short runbook for it.
6. Measure detection time for each case and suggest improvements.

## What to hand in

A link to your rules (code or IaC) and a text answer with alert evidence, detection times and the runbook.

## How it's graded

| Criterion | Points |
| --- | --- |
| Logging and threat detection correctly enabled | 4 |
| Five correct detections | 8 |
| Alert routing | 3 |
| Safe simulations with evidence | 5 |
| Runbook and detection-time analysis | 5 |
