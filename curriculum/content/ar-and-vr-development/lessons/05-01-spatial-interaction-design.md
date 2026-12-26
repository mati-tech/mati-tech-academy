---
title: Spatial interaction design
module: 5
position: 1
minutes: 40
objectives:
  - Size targets in angular units
  - Place UI comfortably
  - Give clear feedback
skills: [xr-spatial-foundations, xr-application-development]
sources:
  - title: "Apple: Human Interface Guidelines, designing for visionOS"
    url: https://developer.apple.com/design/human-interface-guidelines/designing-for-visionos
  - title: "Microsoft: Mixed reality design, text in Unity and comfort guidelines"
    url: https://learn.microsoft.com/en-us/windows/mixed-reality/design/comfort
  - title: "Fitts: The information capacity of the human motor system (1954)"
    url: https://doi.org/10.1037/h0055392
---

## Why this matters

On a phone, a button is 44 points wide and that's it. In XR, the same button can be 30 cm from your face or 5 m away, so its physical size means nothing on its own; what matters is the **angle** it covers in your view. Where you put UI also matters: too high and arms tire, too close and eyes strain, too far and text is unreadable. Spatial interaction design turns these constraints into layouts that feel effortless.

## Thinking in angles

The angular size of an object of size s at distance d is θ = 2·atan(s / 2d). Platforms give guidance in angular terms (or in "points" that scale with distance, as in visionOS). The example works out how big buttons and text must be at different distances, given a minimum angle for comfortable targeting and the headset's pixels per degree for legible text:

```python
import math
def size_for_angle(deg, d): return 2 * d * math.tan(math.radians(deg) / 2)
def angle_of(size, d): return math.degrees(2 * math.atan(size / (2 * d)))
min_target_deg = 1.5                         # a commonly used minimum for ray or gaze targets (degrees)
ppd = 20                                     # pixels per degree of a typical headset
min_xheight_px = 8                           # rough minimum pixel height of lower-case letters for comfortable reading
print(f"{'distance':>8} {'button for 1.5 deg':>20} {'min text x-height':>18} {'cap height approx.':>18}")
for d in (0.5, 1.0, 2.0, 4.0):
    xh = size_for_angle(min_xheight_px / ppd, d)
    print(f"{d:6.1f} m {size_for_angle(min_target_deg, d) * 100:17.1f} cm {xh * 1000:15.1f} mm {xh * 1.45 * 1000:15.1f} mm")
print(f"a 44 x 44 mm phone-sized button held 2 m away covers {angle_of(0.044, 2.0):.2f} deg: too small for a jittery ray")
def fitts_time(dist_deg, width_deg, a=0.2, b=0.15):                 # Fitts' law with illustrative constants (seconds)
    return a + b * math.log2(dist_deg / width_deg + 1)
for w in (0.8, 1.5, 3.0, 5.0):
    print(f"target {w:3.1f} deg wide, 30 deg away: predicted selection time {fitts_time(30, w):.2f} s")
```

```text
distance   button for 1.5 deg  min text x-height cap height approx.
   0.5 m               1.3 cm             3.5 mm             5.1 mm
   1.0 m               2.6 cm             7.0 mm            10.1 mm
   2.0 m               5.2 cm            14.0 mm            20.2 mm
   4.0 m              10.5 cm            27.9 mm            40.5 mm
a 44 x 44 mm phone-sized button held 2 m away covers 1.26 deg: too small for a jittery ray
target 0.8 deg wide, 30 deg away: predicted selection time 0.99 s
target 1.5 deg wide, 30 deg away: predicted selection time 0.86 s
target 3.0 deg wide, 30 deg away: predicted selection time 0.72 s
target 5.0 deg wide, 30 deg away: predicted selection time 0.62 s
```

Because angular size shrinks with distance, a button that's comfortable at arm's length must be about four times wider at 2 m. Text must also be larger than designers expect from monitors: with about 20 pixels per degree, letters need roughly 0.4 degrees of x-height to have enough pixels, around 7 mm at 1 m. **Fitts' law** predicts that selection time grows with the logarithm of distance over width: doubling a small target's size saves noticeable time and reduces errors, especially with noisy hand tracking.

## Placing UI

- **World-locked** UI (fixed in the room or on objects) feels natural and is the default for MR.
- **Body-locked or lazy-follow** UI follows the user loosely (menus that drift back into view).
- **Head-locked** UI (fixed to the face) only for brief notifications, if at all.
- Comfortable zone: content slightly below eye level, within about ±30 degrees horizontally of where the user faces, at about 1–2 m for reading (vergence comfort, lesson 1.2), and within arm's reach (about 0.5 m) for direct-touch panels at chest height.
- Curve wide panels around the user so all parts face them.
- Respect the real world in MR: don't cover the user's view of people, doors and stairs.

## Feedback and affordances

- **Hover**: highlight, slight scale or glow when a ray, gaze or finger approaches.
- **Press**: visible depression, sound, haptic pulse; for poke buttons, a surface the finger "pushes in".
- **Release and result**: a clear change, confirmation sound.
- **Affordances**: handles on movable panels, grab points on objects, outlines on interactable items.
- **Spatial audio** helps users find things outside their view.

## Common mistakes

- **Sizing in pixels or centimetres** without considering distance.
- **Head-locked menus** that follow every movement.
- **UI behind or far beside the user.**
- **Small fonts copied from desktop designs.**
- **No hover state**, so users can't tell what they're targeting.

## Try it

You're converting a desktop settings screen (dense lists, 12 px text, small checkboxes) into a VR menu. Describe three changes.

Possible answer: enlarge everything in angular terms: at 1.5 m, make rows at least about 4 cm tall and text x-height at least about 1 cm, and checkboxes at least 1.5 degrees (about 4 cm); split dense lists into tabs or pages with fewer items; place the panel world-locked or lazy-follow, slightly below eye level and curved, at about 1.5 m; and add hover highlights, press sounds and haptics.

## Summary

- Size targets and text by angle, not by physical size; distant UI must be much larger.
- Place UI world-locked or lazy-follow, below eye level, within a comfortable horizontal range and reading distance.
- Fitts' law favours larger targets; give hover, press and result feedback with visuals, sound and haptics.

## Key terms

- **Angular size:** The angle an object covers in the user's view.
- **World-locked:** Fixed relative to the real or virtual world.
- **Head-locked:** Fixed relative to the user's head.
- **Fitts' law:** A model of pointing time based on target distance and width.
- **Affordance:** A visual cue showing how something can be used.
