---
title: Build a layered policy set
kind: homework
submit: [link, text]
points: 15
minutes: 210
---

## Task

In a trial or developer tenant of an endpoint management tool (Intune or another), or in a lab with Group Policy if no tenant is available:

1. Create a baseline security policy, a department policy (for example Finance with stricter screen lock) and one documented exception, using a naming convention.
2. Assign them to dynamic groups with a pilot group first; enrol at least one Windows VM.
3. Deliberately create a conflict, show how the tool reports it, and resolve it so one policy owns the setting.
4. Export the MDM diagnostic report (or `gpresult /h`) from the VM and show the applied values.
5. Write a one-page policy document: purpose, owner, settings, deviations and review date.

## What to hand in

Screenshots or exported JSON of the policies, the diagnostic evidence and the policy document.

## How it's graded

| Criterion | Points |
| --- | --- |
| Layered, well-named policies | 4 |
| Correct targeting with pilot | 3 |
| Conflict shown and resolved | 4 |
| Evidence and documentation | 4 |
