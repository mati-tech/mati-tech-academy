---
title: Accessibility and inclusive XR
module: 5
position: 2
minutes: 40
objectives:
  - Support seated, one-handed and low-vision use
  - Offer comfort options
  - Test with diverse users
skills: [xr-application-development]
sources:
  - title: "W3C: XR Accessibility User Requirements (XAUR)"
    url: https://www.w3.org/TR/xaur/
  - title: "W3C: Web Content Accessibility Guidelines (WCAG) 2.2, contrast"
    url: https://www.w3.org/TR/WCAG22/#contrast-minimum
  - title: "XR Access initiative"
    url: https://xraccess.org/
---

## Why this matters

XR asks a lot of the body: standing, turning, reaching, seeing in stereo, hearing direction, holding controllers with both hands. Many people can't do all of these: wheelchair users, people with one hand or limited strength, people with low vision or no stereo vision, deaf and hard-of-hearing users, people prone to motion sickness or seizures. Designing for them makes XR better for everyone (seated play, one-handed modes and captions help in many situations) and is increasingly a legal and procurement requirement for training and workplace apps.

## What to support

The W3C's XR Accessibility User Requirements (XAUR) and community guidelines cover needs such as:

- **Mobility**: seated mode and height recalibration; reachable UI; one-handed and either-handed play; remappable inputs; alternatives to fine motor gestures; adjustable hold vs toggle.
- **Vision**: scalable text and UI, high contrast, not relying on colour alone, screen-reader-like descriptions, audio cues, magnification, settings for users without stereo depth perception.
- **Hearing**: captions and subtitles placed in the scene (with speaker direction), visual alerts for important sounds, mono audio option.
- **Cognitive**: clear instructions, the ability to pause, consistent controls, reduced clutter.
- **Comfort and safety**: locomotion options, vignettes, reduced motion, no rapid flashing (seizure risk), session reminders.

## Checking reach and contrast

The example checks whether UI elements in a training app are reachable for standing and seated users (simple reach envelope relative to shoulder height), and computes WCAG contrast ratios for a label colour over the bright and dark passthrough backgrounds it might appear on:

```python
import math
def reachable(item, eye_h, arm=0.62):                         # item = (height m, forward distance m); shoulder ~0.15 m below eye
    shoulder = eye_h - 0.15
    return math.dist((item[0], item[1]), (shoulder, 0.0)) <= arm and item[0] >= 0.35
items = {"start button": (1.35, 0.45), "top shelf tool": (1.95, 0.35), "floor crate handle": (0.20, 0.40), "side panel": (1.10, 0.30)}
users = {"standing adult (eye 1.65 m)": 1.65, "seated or wheelchair user (eye 1.20 m)": 1.20}
for who, eye in users.items():
    print(f"{who}: " + ", ".join(f"{k} {'ok' if reachable(v, eye) else 'OUT OF REACH'}" for k, v in items.items()))
def luminance(rgb):
    def ch(c):
        c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(ch, rgb); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True); return (la + 0.05) / (lb + 0.05)
label = (255, 255, 255)
for bg_name, bg in [("dark room", (40, 40, 45)), ("sunlit wall", (230, 225, 210)), ("its own dark backplate", (30, 30, 35))]:
    c = contrast(label, bg)
    print(f"white label over {bg_name:32} contrast {c:5.2f}:1  {'meets' if c >= 4.5 else 'fails'} the WCAG 4.5:1 minimum for text")
```

```text
standing adult (eye 1.65 m): start button ok, top shelf tool ok, floor crate handle OUT OF REACH, side panel ok
seated or wheelchair user (eye 1.20 m): start button ok, top shelf tool OUT OF REACH, floor crate handle OUT OF REACH, side panel ok
white label over dark room                        contrast 14.67:1  meets the WCAG 4.5:1 minimum for text
white label over sunlit wall                      contrast  1.31:1  fails the WCAG 4.5:1 minimum for text
white label over its own dark backplate           contrast 16.60:1  meets the WCAG 4.5:1 minimum for text
```

A seated user can't reach the top-shelf tool or the crate on the floor, and for the standing user the floor handle is also out of reach: provide recalibrated heights, grab-at-a-distance, or a "bring object to me" button. White text over passthrough is readable in a dark room but nearly invisible against a sunlit wall: put text on its own semi-opaque **backplate** so contrast doesn't depend on whatever is behind it. WCAG targets screens, but its contrast formula is a good minimum for XR text.

## Inclusive testing

- Recruit testers with different bodies, abilities, ages and XR experience; include people who get motion sick easily.
- Test seated, standing, left-handed, one-handed, with glasses, in bright and dim rooms.
- Provide an accessibility settings menu on first launch, and make settings available any time.
- Document accessibility features in store listings; organisations buying training apps often require it.

## Common mistakes

- **Assuming standing users with two hands.**
- **Floor-level or overhead interactions** with no alternatives.
- **Captions fixed to the face** or missing speaker direction.
- **Colour-only cues** (red vs green status).
- **Flashing effects** without a reduced-motion option.

## Try it

Your VR safety-training app requires the user to crouch to inspect pipes under a machine and listen for a hissing leak. How would you make it accessible?

Possible answer: let users trigger a "crouch" or height-adjust action instead of physically crouching (or bring a view of the pipes up with a magnifier or inspection camera); provide visual indicators for the leak (steam particles, a captioned sound icon with direction arrow) as well as spatial audio; allow seated mode and one-handed controls; and offer a hint system and adjustable time limits.

## Summary

- XR accessibility covers mobility, vision, hearing, cognition and comfort; the W3C XAUR describes user needs.
- Recalibrate heights, keep UI reachable, offer alternatives to physical actions, caption sounds spatially and ensure text contrast with backplates.
- Test with diverse users and offer accessibility settings from the start.

## Key terms

- **Seated mode:** A mode that adapts content heights and interactions for seated users.
- **Backplate:** A solid or semi-opaque panel behind text to guarantee contrast.
- **Contrast ratio:** The WCAG measure of luminance difference between text and background.
- **Remappable input:** Controls users can reassign.
- **XAUR:** W3C's XR Accessibility User Requirements.
