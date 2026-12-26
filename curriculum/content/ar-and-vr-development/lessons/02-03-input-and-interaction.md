---
title: Input and interaction
module: 2
position: 3
minutes: 40
objectives:
  - Use controllers, hands, gaze and voice
  - Implement ray and direct interaction
  - Filter noisy input
skills: [xr-tracking-rendering, xr-application-development]
sources:
  - title: "Casiez, Roussel and Vogel: 1€ filter, a simple speed-based low-pass filter for noisy input (CHI 2012)"
    url: https://gery.casiez.net/1euro/
  - title: "Khronos: OpenXR hand tracking extension (XR_EXT_hand_tracking)"
    url: https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html#XR_EXT_hand_tracking
  - title: "Unity XR Interaction Toolkit documentation"
    url: https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.0/manual/index.html
---

## Why this matters

In XR, users act with their bodies: pointing, grabbing, pinching, looking, speaking. Each input method has different precision, fatigue and reliability, and raw tracking data is noisy: a hand-tracking ray jitters by a few millimetres every frame, which becomes centimetres at a distant button. Good XR interaction combines the right input method with careful filtering, generous targets and clear feedback.

## Input methods

| Input | Strengths | Weaknesses |
|---|---|---|
| **Tracked controllers** | Precise, buttons and haptics, reliable | Must be held; less natural |
| **Hand tracking** | Natural, nothing to hold | Noisy, occlusion, no haptics, fatigue |
| **Eye gaze** | Fast targeting, foveation | Unintentional selection ("Midas touch"), privacy |
| **Voice** | Hands-free, good for commands and text | Noisy places, privacy, discoverability |
| **Head gaze** | Works everywhere | Slow, tiring |

Common patterns: **ray** (point from a hand or controller), **direct** touch and grab within arm's reach, **poke** for buttons, **gaze and pinch** (look to target, pinch to select).

## Rays and filters

The example simulates a hand-tracking ray aimed at a 4 cm button 2 m away, with realistic jitter in the hand's orientation, then applies two filters: a simple exponential smoother and the **1€ filter** (Casiez et al., 2012), which smooths strongly when the hand is still and lightly when it moves fast. It measures how often the ray is on the button while the user holds still, and how much each filter lags behind a quick move:

```python
import numpy as np
rng = np.random.default_rng(1)
rate, dist_m, button_r = 90, 2.0, 0.02                           # Hz, distance to button, button radius (m)
t = np.arange(0, 3, 1 / rate)
true_angle = np.where(t < 2, 0.0, np.radians(10))                # hold still for 2 s, then a quick 10-degree move
measured = true_angle + rng.normal(0, np.radians(0.6), t.size)  # hand-tracking orientation jitter
def exponential(x, alpha=0.15):
    y = np.empty_like(x); y[0] = x[0]
    for i in range(1, len(x)): y[i] = y[i - 1] + alpha * (x[i] - y[i - 1])
    return y
def one_euro(x, min_cutoff=0.5, beta=8.0, d_cutoff=1.0):
    a = lambda cutoff: 1 / (1 + rate / (2 * np.pi * cutoff))
    y = np.empty_like(x); y[0] = x[0]; dx = 0.0
    for i in range(1, len(x)):
        dx = dx + a(d_cutoff) * ((x[i] - x[i - 1]) * rate - dx)
        cutoff = min_cutoff + beta * abs(dx)
        y[i] = y[i - 1] + a(cutoff) * (x[i] - y[i - 1])
    return y
for name, sig in [("raw", measured), ("exponential", exponential(measured)), ("1 euro filter", one_euro(measured))]:
    still = np.abs(np.tan(sig[(t > 0.5) & (t < 2)]) * dist_m) < button_r
    after = t >= 2; reach = t[after][np.argmax(np.abs(sig[after] - np.radians(10)) < np.radians(1))] - 2
    print(f"{name:14} ray on the button while holding still: {still.mean():5.1%};  reaches the new target within 1 deg after {reach * 1000:4.0f} ms")
pinch = 0.012 + rng.normal(0, 0.0015, 300); pinch[100:200] -= 0.008      # thumb-index distance (m); a real pinch in the middle
naive = pinch < 0.010
state, hyst = False, []
for d in pinch:
    state = d < 0.008 if not state else d < 0.014                          # pinch starts below 8 mm, ends above 14 mm
    hyst.append(state)
toggles = lambda s: int(np.sum(np.diff(np.array(s, int)) != 0))
print(f"pinch state changes: single threshold {toggles(naive)}, with hysteresis {toggles(hyst)} (one real pinch = 2 changes)")
```

```text
raw            ray on the button while holding still: 74.6%;  reaches the new target within 1 deg after    0 ms
exponential    ray on the button while holding still: 100.0%;  reaches the new target within 1 deg after  156 ms
1 euro filter  ray on the button while holding still: 100.0%;  reaches the new target within 1 deg after   44 ms
pinch state changes: single threshold 33, with hysteresis 2 (one real pinch = 2 changes)
```

Raw jitter keeps the ray on a small, distant button only about three quarters of the time, which feels like the button "flickers". Both filters hold the ray steadily on it; the exponential filter then lags about 156 ms behind the deliberate move, while the 1€ filter catches up in about 44 ms, because it relaxes smoothing when speed is high. For pinch detection, a single threshold toggles many times as noise crosses it; **hysteresis** (different thresholds to start and end a pinch) reports exactly the two changes of the one real pinch. Toolkits add debouncing and confidence values on top.

## Interaction design rules

- Make far targets **big** (angular size, lesson 5.1) and use **snapping** or target assistance for rays.
- Give feedback for every state: hover highlight, press, release; add haptics on controllers and sound for hands.
- Avoid long arm-raised interactions ("gorilla arm" fatigue): put frequent UI low and close.
- Offer alternatives: ray and direct, controllers and hands, voice for text.
- Use the platform's input abstraction (OpenXR **actions**, lesson 4.1) rather than hard-coding buttons.

## Common mistakes

- **Raw tracking data** driving UI with no filtering.
- **Tiny targets** at a distance.
- **Gaze as a click** without dwell or confirmation.
- **No feedback** for hover and press.
- **Designing only for one input method.**

## Try it

Users of your hand-tracked AR menu say buttons sometimes activate twice or not at all. Suggest three fixes.

Possible answer: add hysteresis and a short debounce (for example, ignore a new pinch within 150 ms of a release) to pinch detection, and use the runtime's pinch strength or confidence; filter the aiming ray with a 1€ filter and make buttons larger with a small hover-snap radius; give clear hover and press feedback (highlight, sound) so users know when a press registered; and test in different lighting where hand tracking quality varies.

## Summary

- Controllers, hands, gaze and voice each trade off precision, comfort and reliability; combine them.
- Filter noisy tracking with speed-adaptive filters such as the 1€ filter; use hysteresis for gestures.
- Large targets, clear feedback, low arm effort and portable input abstractions make interaction reliable.

## Key terms

- **Ray interaction:** Selecting objects by pointing a virtual ray.
- **Direct interaction:** Touching or grabbing objects within reach.
- **1€ filter:** A speed-adaptive low-pass filter for noisy input.
- **Hysteresis:** Using different thresholds for entering and leaving a state.
- **Midas touch problem:** Unintended selection when looking at things.
