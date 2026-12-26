---
title: Building a VR experience
module: 4
position: 2
minutes: 45
objectives:
  - Implement comfortable locomotion
  - Build grabbable objects and physics
  - Structure a VR scene
skills: [xr-application-development]
sources:
  - title: "Unity XR Interaction Toolkit: locomotion"
    url: https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.0/manual/locomotion.html
  - title: "Meta: Locomotion comfort and usability"
    url: https://developers.meta.com/horizon/resources/locomotion-comfort-usability/
  - title: "Godot XR Tools documentation"
    url: https://godotvr.github.io/godot-xr-tools/
---

## Why this matters

The core loop of most VR experiences is: move somewhere, pick something up, do something with it. Each step hides design and engineering problems that don't exist on flat screens: moving without making people sick, grabbing objects so they feel solid, throwing so the object goes where the hand meant it to go, and keeping the user safe in their real room. Getting these basics right is what makes VR feel "good".

## Locomotion

| Technique | Comfort | Notes |
|---|---|---|
| **Room-scale walking** | Best | Limited by the real play area; guardian/boundary systems keep users safe |
| **Teleport** | Very comfortable | Arc to a valid spot, fade or blink; can break immersion |
| **Snap turn** | Comfortable | Instant 30–45 degree turns |
| **Smooth locomotion** | Less comfortable for many | Joystick movement; add vignette, keep speed constant, no acceleration |
| **Smooth turn** | Least comfortable for many | Offer as an option only |
| **Vehicles, climbing, arm-swing** | Varies | Cockpits and user-driven motion help |

Offer several and remember the user's choice.

## Teleport arcs and throwing

The teleport arc is a projectile path from the controller; where it meets a valid floor is the destination. Throwing uses the hand's velocity at release, which must be estimated from noisy tracking. The example computes arc landing points for different controller pitches and checks a maximum distance, then compares throwing velocity estimated from the last frame only with a least-squares fit over the last few frames:

```python
import numpy as np
def teleport_target(origin, pitch_deg, speed=7.0, g=9.81, floor_y=0.0, max_dist=5.5, step=1 / 90):
    v = np.array([0.0, np.sin(np.radians(pitch_deg)), -np.cos(np.radians(pitch_deg))]) * speed
    p = np.array(origin, float)
    for i in range(1, 400):
        nxt = p + v * step; v = v + np.array([0, -g, 0]) * step
        if nxt[1] <= floor_y:
            dist = np.linalg.norm((nxt - origin)[[0, 2]])
            return dist, ("valid" if dist <= max_dist else "too far: clamp or reject")
        p = nxt
    return None, "no floor hit"
for pitch in (-20, 0, 20, 45, 70):
    dist, status = teleport_target([0, 1.2, 0], pitch)
    print(f"controller pitched {pitch:+3d} deg: lands {dist:4.1f} m away ({status})")
rng = np.random.default_rng(5)
rate = 90; t = np.arange(12) / rate
true_v = np.array([0.5, 2.0, -6.0])                             # hand velocity at release (m/s)
positions = np.outer(t, true_v) + rng.normal(0, 0.002, (12, 3))  # 2 mm tracking noise per frame
last_frame = (positions[-1] - positions[-2]) * rate
fit = np.polyfit(t[-6:], positions[-6:], 1)[0]                   # slope over the last 6 frames
for name, est in [("last frame only", last_frame), ("fit over 6 frames", fit)]:
    err = np.linalg.norm(est - true_v)
    angle = np.degrees(np.arccos(est @ true_v / np.linalg.norm(est) / np.linalg.norm(true_v)))
    print(f"{name:18} velocity {np.round(est, 2)} m/s, error {err:.2f} m/s, direction off by {angle:.1f} deg")
```

```text
controller pitched -20 deg: lands  2.0 m away (valid)
controller pitched  +0 deg: lands  3.6 m away (valid)
controller pitched +20 deg: lands  5.3 m away (valid)
controller pitched +45 deg: lands  6.0 m away (too far: clamp or reject)
controller pitched +70 deg: lands  3.6 m away (valid)
last frame only    velocity [ 0.68  1.81 -6.06] m/s, error 0.27 m/s, direction off by 2.4 deg
fit over 6 frames  velocity [ 0.48  1.98 -5.98] m/s, error 0.04 m/s, direction off by 0.2 deg
```

Steeper arcs land farther away up to around 45 degrees, beyond which they come down closer again, as with any projectile (this is also why a teleport arc feels natural: users aim like throwing a ball). Destinations beyond the maximum distance (5.5 m here, so the 45-degree arc is rejected) must be clamped or rejected, and valid targets restricted to walkable surfaces (navigation meshes) so users can't teleport into walls. For throwing, a single frame's difference amplifies the millimetre tracking noise by the frame rate; fitting over several frames gives a much more accurate velocity and direction. Toolkits do this for you, but custom grab code often gets it wrong.

## Grabbing and physics

- **Grab types**: direct (hand touches object), distance grab (ray), snap to a predefined grip pose (tools, weapons), or physics-based joints (heavy objects lag behind the hand).
- **Kinematic vs physics hands**: kinematic hands go through walls; physics hands stop at surfaces but can feel "disconnected". Many games show a ghost hand when the real hand is inside geometry.
- Use attach points so a mug is held by its handle; offer two-handed grabs for long objects.
- Run physics at a fixed rate matching or dividing the display rate to avoid jitter; interpolate rendering.

## Structuring a VR scene

- An **XR origin (rig)** with camera and controllers; locomotion moves the rig, not the camera.
- **Interactors** (hands, rays) and **interactables** (objects, UI) with clear layers and events.
- Scale: 1 unit = 1 metre; real heights for tables (about 0.75 m) and doors.
- A safe start: a calm, well-lit starting area, the floor at the right height, tutorials that teach locomotion and grabbing.
- Respect the play boundary and pause or warn when the user leaves it.

## Common mistakes

- **Moving the camera instead of the rig**, fighting the tracking.
- **Teleporting into walls** or off-map.
- **Last-frame velocity for throws.**
- **Objects at the wrong scale.**
- **Only smooth locomotion**, with no comfort options.

## Try it

Players say throwing a ball in your VR game "goes sideways" sometimes. What's the likely cause and fix?

Possible answer: the release velocity is probably taken from a single frame's position difference (or the frame after release, when the hand is already slowing down), so tracking noise and timing skew it. Estimate velocity from a least-squares fit or average over the last 50–100 ms before release, use the controller's reported velocity and angular velocity from the runtime when available, apply it at the exact release time, and include angular velocity so spin is preserved.

## Summary

- Offer teleport and snap turning alongside smooth locomotion, with comfort aids; respect real play areas.
- Teleport arcs are projectile paths clamped to valid surfaces and distances.
- Estimate throw velocity over several frames, use attach points and fixed-rate physics, and structure scenes around an XR rig, interactors and interactables at real scale.

## Key terms

- **Locomotion:** Moving the user through a virtual world.
- **Teleport:** Instantly moving the user to a chosen point.
- **Snap turn:** Rotating the view in discrete steps.
- **XR origin (rig):** The object holding the camera and controllers.
- **Interactable:** An object users can grab, poke or select.
