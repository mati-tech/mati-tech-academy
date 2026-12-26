---
title: Human perception and comfort
module: 1
position: 2
minutes: 35
objectives:
  - Explain depth cues and field of view
  - Describe causes of simulator sickness
  - Apply comfort guidelines
skills: [xr-spatial-foundations]
sources:
  - title: "LaValle: Virtual Reality, chapters on perception and health"
    url: https://lavalle.pl/vr/
  - title: "Shibata et al.: The zone of comfort, predicting visual discomfort with stereo displays (Journal of Vision, 2011)"
    url: https://doi.org/10.1167/11.8.11
  - title: "Meta: Designing for comfort in VR"
    url: https://developers.meta.com/horizon/resources/locomotion-comfort-usability/
---

## Why this matters

An XR app talks directly to the user's visual and vestibular systems. When what the eyes see disagrees with what the inner ear feels, or when the display lags behind head motion, many people feel dizzy, sweaty or nauseous: **simulator sickness** (often called cybersickness or VR sickness). A brilliant app that makes people ill fails. Understanding perception tells you which design choices are safe and which need care.

## How we perceive depth

- **Monocular cues**: size, occlusion, perspective, shading, texture gradients, motion parallax (closer things move faster as you move your head).
- **Binocular cues**: **stereopsis** (each eye sees a slightly different image) and **vergence** (eyes rotate inwards for near objects).
- **Accommodation**: the eye's lens focuses at the object's distance.

In most headsets, the display is at one fixed optical focal distance (often around 1–2 m), but stereo images make the eyes converge at the virtual object's distance. This **vergence–accommodation conflict** strains the eyes for content very close to the user.

## The main causes of discomfort

1. **Vection**: seeing yourself move (smooth locomotion, acceleration, rotation) while your body is still.
2. **Latency**: delay between head motion and the image updating (**motion-to-photon latency**); a widely used target is under about 20 ms.
3. **Low or unstable frame rates** and judder.
4. **Incorrect stereo or scale** (wrong interpupillary distance, objects at the wrong size).
5. **Close content** causing vergence–accommodation conflict.
6. **Physical factors**: heat, weight, poor fit, flicker.

## Latency and focus, measured

The example computes how far the image is wrong during head turns for different latencies, and how much vergence–accommodation conflict content at various distances causes for a headset focused at 1.5 m (in **diopters**, 1 / distance in metres; a commonly used comfort guideline is to keep the mismatch within roughly half a diopter, consistent with the "zone of comfort" research by Shibata et al.):

```python
for head_speed in (50, 200):                                     # degrees per second: a gentle look vs a quick turn
    row = ", ".join(f"{lat} ms -> {head_speed * lat / 1000:.1f} deg" for lat in (10, 20, 50, 100))
    print(f"head turning {head_speed:3d} deg/s: image error {row}")
focal_m = 1.5
for d in (0.25, 0.4, 0.5, 0.75, 1.0, 1.5, 3.0, 10.0):
    conflict = abs(1 / d - 1 / focal_m)
    verdict = "comfortable" if conflict <= 0.5 else "strain over time" if conflict <= 1.0 else "avoid for long viewing"
    print(f"content at {d:5.2f} m: vergence-accommodation conflict {conflict:4.2f} D  {verdict}")
```

```text
head turning  50 deg/s: image error 10 ms -> 0.5 deg, 20 ms -> 1.0 deg, 50 ms -> 2.5 deg, 100 ms -> 5.0 deg
head turning 200 deg/s: image error 10 ms -> 2.0 deg, 20 ms -> 4.0 deg, 50 ms -> 10.0 deg, 100 ms -> 20.0 deg
content at  0.25 m: vergence-accommodation conflict 3.33 D  avoid for long viewing
content at  0.40 m: vergence-accommodation conflict 1.83 D  avoid for long viewing
content at  0.50 m: vergence-accommodation conflict 1.33 D  avoid for long viewing
content at  0.75 m: vergence-accommodation conflict 0.67 D  strain over time
content at  1.00 m: vergence-accommodation conflict 0.33 D  comfortable
content at  1.50 m: vergence-accommodation conflict 0.00 D  comfortable
content at  3.00 m: vergence-accommodation conflict 0.33 D  comfortable
content at 10.00 m: vergence-accommodation conflict 0.57 D  strain over time
```

At 20 ms, a quick head turn already shifts the image by about 4 degrees for that moment; at 100 ms the world visibly "swims". That's why runtimes predict head pose and reproject frames (lesson 3.2). For this headset, content from about 1 m to a few metres is in the comfortable range; 0.75 m and very distant content slightly exceed the half-diopter guideline (a mild mismatch, fine for most uses), while content within about half a metre has a large mismatch and should be brief (an inspected object brought close) rather than where users must read for minutes.

## Comfort guidelines

- Keep the frame rate at the display's refresh rate (72–120 Hz), always.
- Never move the camera without the user's intent; avoid acceleration, camera shake and forced rotation.
- Offer **teleport** and **snap turning** alongside smooth movement; add a **vignette** (narrowing the view) during smooth motion.
- Keep a stable horizon and reference frame (a cockpit, a floor grid).
- Place reading content at about 1–3 m, text large enough (angular size, lesson 5.1).
- Respect real-world scale and the user's height.
- Short sessions for new users; let them stop easily.

## Common mistakes

- **Moving the user's view automatically** (cutscenes that pan the camera).
- **UI attached rigidly to the face** ("head-locked" text), which is hard to read and uncomfortable.
- **Frame drops** during loading or heavy scenes.
- **Content too close** for long periods.
- **Testing only with experienced users** who've adapted.

## Try it

A team builds a VR roller-coaster for a theme-park website preview. Testers report nausea. Suggest three changes.

Possible answer: make the motion more predictable and less intense (fewer sudden accelerations and drops, no rotation the user didn't initiate) and offer a "comfort mode" with a cockpit or car frame filling the lower view; add a vignette during fast motion; ensure the frame rate never drops below the refresh rate; and offer a shorter or seated preview, warning new users and letting them stop at any time.

## Summary

- We perceive depth through monocular cues, stereopsis, vergence and accommodation; headsets have a fixed focal distance, causing vergence–accommodation conflict for near content.
- Simulator sickness comes mainly from visual-vestibular conflict, latency and unstable frame rates.
- Keep frame rates high and latency low, give users control of motion, offer comfort options and place content at comfortable distances.

## Key terms

- **Simulator sickness:** Discomfort caused by conflicting motion cues in simulated environments.
- **Vection:** The illusion of self-motion from visual input.
- **Motion-to-photon latency:** Delay from movement to the updated image.
- **Vergence–accommodation conflict:** Mismatch between where eyes converge and where they focus.
- **Diopter:** Optical power, 1 divided by focal distance in metres.
