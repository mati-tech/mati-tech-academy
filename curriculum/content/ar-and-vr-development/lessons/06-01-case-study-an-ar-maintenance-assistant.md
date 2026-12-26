---
title: "Case study: an AR maintenance assistant"
module: 6
position: 1
minutes: 45
objectives:
  - Plan an AR work-instruction app
  - Choose tracking and devices
  - Measure the results
skills: [xr-tracking-rendering, xr-application-development]
sources:
  - title: "Microsoft: Dynamics 365 Guides overview"
    url: https://learn.microsoft.com/en-us/dynamics365/mixed-reality/guides/
  - title: "PTC: Vuforia Model Targets"
    url: https://developer.vuforia.com/library/model-targets/model-targets-overview
  - title: "Efron and Tibshirani: An Introduction to the Bootstrap"
    url: https://doi.org/10.1201/9780429246593
---

## Why this matters

Some of the most successful XR deployments aren't games but work instructions: showing a technician exactly which bolt to loosen, in which order, overlaid on the real machine. Manufacturers, airlines and energy companies use AR guides to reduce errors, train new staff faster and get remote help from experts. This case study (a fictional company, with realistic numbers) follows such a project from idea to measured results, combining tracking, interaction, comfort and evaluation.

## The situation

A company maintains 140 packaging machines at customer sites. A quarterly service procedure (replacing a sealing unit) has 23 steps; new technicians take far longer than experienced ones and make mistakes (wrong torque, forgotten sensor reconnection) that cause call-backs. Paper manuals and PDF tablets are hard to follow with dirty hands in noisy factories.

## Design decisions

1. **Device**: hands-free matters (both hands on tools), so a head-worn MR device or passthrough headset with hand tracking and voice; tablets as a fallback for short tasks. Safety glasses compatibility and battery for a 90-minute job were checked.
2. **Tracking**: **model tracking** of the machine from its CAD data (precise registration over a large object), plus small markers on parts where the model is ambiguous; device VIO keeps content stable when the technician looks away.
3. **Content**: per step, a 3D arrow or ghosted animation on the real part, short text (large, on backplates), torque values, photos of correct results; voice commands ("next", "repeat") because hands are busy and dirty.
4. **Verification**: for critical steps, the technician confirms by voice and takes a photo; a remote expert can join a video call seeing the technician's view and drawing annotations anchored in 3D.
5. **Comfort and safety**: world-locked content only, nothing obscuring hazards, passthrough always on; sessions with breaks.
6. **Authoring**: engineers author steps from CAD in a desktop tool, so guides can be updated without developers.

## Measuring the pilot

Twelve technicians (six new, six experienced) performed the procedure with paper instructions and with the AR guide in a counterbalanced order. The example analyses the (illustrative) results with a bootstrap confidence interval for the time saving and compares error rates:

```python
import numpy as np
rng = np.random.default_rng(11)
paper = {"new": [118, 131, 109, 142, 125, 137], "experienced": [74, 69, 81, 77, 72, 79]}   # minutes per procedure
ar = {"new": [86, 97, 84, 101, 92, 95], "experienced": [70, 68, 75, 74, 69, 77]}
errors_paper = {"new": 11, "experienced": 3}; errors_ar = {"new": 3, "experienced": 2}       # errors across 6 runs each
for group in ("new", "experienced"):
    p, a = np.array(paper[group]), np.array(ar[group])
    diff = p - a                                                   # same technicians, paired
    boots = [rng.choice(diff, diff.size).mean() for _ in range(10000)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    print(f"{group:11} paper {p.mean():5.1f} min, AR {a.mean():5.1f} min, saving {diff.mean():4.1f} min "
          f"(95% bootstrap CI {lo:4.1f} to {hi:4.1f}); errors {errors_paper[group]} -> {errors_ar[group]}")
gap_paper = np.mean(paper["new"]) - np.mean(paper["experienced"]); gap_ar = np.mean(ar["new"]) - np.mean(ar["experienced"])
print(f"gap between new and experienced technicians: {gap_paper:.0f} min with paper, {gap_ar:.0f} min with AR")
jobs_per_year, cost_per_min, callback_cost = 140 * 4, 1.5, 900
callbacks_avoided = jobs_per_year * 0.5 * (errors_paper["new"] - errors_ar["new"]) / 6 * 0.3   # half of jobs by new staff; 30% of errors cause call-backs
saving = jobs_per_year * 0.5 * (np.mean(paper["new"]) - np.mean(ar["new"])) * cost_per_min + callbacks_avoided * callback_cost
print(f"estimated yearly saving from time and avoided call-backs: about {saving:,.0f}, vs devices, licences and authoring of about 60,000")
```

```text
new         paper 127.0 min, AR  92.5 min, saving 34.5 min (95% bootstrap CI 30.2 to 38.8); errors 11 -> 3
experienced paper  75.3 min, AR  72.2 min, saving  3.2 min (95% bootstrap CI  2.0 to  4.5); errors 3 -> 2
gap between new and experienced technicians: 52 min with paper, 20 min with AR
estimated yearly saving from time and avoided call-backs: about 115,290, vs devices, licences and authoring of about 60,000
```

New technicians saved about half an hour per procedure, with a confidence interval well above zero, and made far fewer errors; experienced technicians saved only about 3 minutes (a real but small effect): AR mainly closes the gap between new and experienced staff, from about 52 to about 20 minutes. With only six people per group, these intervals are wide, and the money estimate rests on assumptions (who performs jobs, how many errors cause call-backs), so the team planned a larger rollout with tracked call-back rates. That's the honest way to present XR results: effect sizes with uncertainty, for the right users.

## Lessons from the rollout

- Factory lighting and reflective metal surfaces caused tracking problems on two machine types; adding a few markers solved them.
- Technicians wanted fewer words and more photos of the correct result.
- Voice commands failed in the loudest areas; a wrist-tap gesture was added.
- Experienced technicians preferred a "checklist only" mode.

## Common mistakes

- **Starting with the device** rather than the task and environment.
- **Too much text** in the field of view.
- **No authoring workflow**, so content goes stale.
- **Measuring opinions only**, not time, errors and call-backs.
- **Ignoring connectivity and safety rules** at customer sites.

## Try it

A hospital wants an AR app to guide nurses setting up an infusion pump. What would you measure in a pilot, and what risks need special attention?

Possible answer: measure set-up time, error rates (wrong settings, missed checks) compared with current training materials, the number of help requests, and nurse confidence and workload (for example NASA-TLX), with enough participants and a counterbalanced design; special risks: patient safety (the app must never be the only check: keep the pump's own confirmations and double-checks), infection control (cleaning headsets, hands-free use), privacy (cameras in patient areas must not record patients), regulatory status if the app influences clinical decisions, and reliability when tracking or Wi-Fi fails.

## Summary

- AR work instructions combine precise tracking (model targets, markers), hands-free interaction, concise world-locked content and an authoring workflow.
- Evaluate with controlled pilots measuring time, errors and outcomes, and report uncertainty; benefits are often largest for less experienced users.
- Rollouts surface environmental problems (lighting, noise, reflections) that need practical fixes.

## Key terms

- **Model target:** Tracking a physical object from its 3D CAD model.
- **Work instruction:** A step-by-step procedure for a task.
- **Counterbalancing:** Varying condition order to cancel learning effects.
- **Bootstrap confidence interval:** An interval estimated by resampling the data.
- **Remote assistance:** An expert helping through the user's view with shared annotations.
