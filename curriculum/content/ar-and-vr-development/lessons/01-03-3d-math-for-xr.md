---
title: 3D math for XR
module: 1
position: 3
minutes: 40
objectives:
  - Use transforms between coordinate spaces
  - Rotate with quaternions
  - Compose head and controller poses
skills: [xr-spatial-foundations]
sources:
  - title: "Khronos: OpenXR specification, spaces and poses"
    url: https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html#spaces
  - title: "Unity manual: Quaternion and Euler rotations"
    url: https://docs.unity3d.com/Manual/QuaternionAndEulerRotationsInUnity.html
  - title: "LaValle: Virtual Reality, chapter 3 (the geometry of virtual worlds)"
    url: https://lavalle.pl/vr/
---

## Why this matters

Everything in XR has a **pose**: a position and an orientation in some coordinate space. The headset reports the head's pose in a tracking space; controllers have poses; anchors, the floor and every virtual object have poses. Rendering, hit testing, grabbing and placing content are all chains of transforms. Get one wrong and the sword sticks out of the player's elbow or the virtual chair floats a metre above the floor. Orientations are stored as **quaternions** in every major XR API, so you need to be comfortable with them.

## Spaces and poses

- **Tracking spaces** (OpenXR reference spaces): `VIEW` (the head), `LOCAL` (origin where the app started, at head height), `STAGE` (floor-level origin of a room-scale play area), plus `LOCAL_FLOOR` in newer versions.
- **Action spaces**: controllers' grip and aim poses.
- **Anchors**: poses fixed to the real world.
- **World space** of your engine: where scene objects live; you place the tracking origin ("XR origin" or "rig") in it.

A pose is a rigid transform: rotate, then translate. As a 4×4 matrix it can be composed with others: `world_from_controller = world_from_rig · rig_from_controller`. Reading names as "target from source" makes composition order obvious: inner names must match.

## Quaternions

A unit quaternion q = (w, x, y, z) represents a rotation by angle θ around unit axis **u**: w = cos(θ/2), (x, y, z) = **u** sin(θ/2). Compared with Euler angles (yaw, pitch, roll), quaternions:

- compose with a multiplication and never suffer **gimbal lock**;
- interpolate smoothly (**slerp**), essential for animation and filtering;
- are compact and cheap to normalise.

Note that q and −q represent the same rotation.

## Poses in code

The example implements quaternion multiplication, rotation of vectors and slerp with NumPy, then composes a player's rig, a controller and an object held in the hand:

```python
import numpy as np
def q_axis(axis, deg):
    a = np.radians(deg) / 2; u = np.array(axis, float) / np.linalg.norm(axis)
    return np.array([np.cos(a), *(u * np.sin(a))])
def q_mul(a, b):
    w1, x1, y1, z1 = a; w2, x2, y2, z2 = b
    return np.array([w1*w2 - x1*x2 - y1*y2 - z1*z2, w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2])
def q_rot(q, v):
    return q_mul(q_mul(q, [0, *v]), q * [1, -1, -1, -1])[1:]
def compose(pa, pb):                      # pose = (position, quaternion); returns pa * pb
    return pa[0] + q_rot(pa[1], pb[0]), q_mul(pa[1], pb[1])
def slerp(a, b, t):
    d = np.dot(a, b)
    if d < 0: b, d = -b, -d               # take the short way round
    th = np.arccos(min(d, 1.0))
    return a if th < 1e-6 else (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)
np.set_printoptions(precision=3, suppress=True)
yaw90 = q_axis([0, 1, 0], 90)                         # Y is up (OpenXR, Unity): turn left by 90 degrees
print("forward (0,0,-1) after a 90-degree left turn:", q_rot(yaw90, [0, 0, -1]))
world_from_rig = (np.array([5.0, 0.0, 2.0]), yaw90)                    # player teleported to (5, 0, 2), facing -X
rig_from_controller = (np.array([0.2, 1.1, -0.4]), q_axis([1, 0, 0], -30))  # right hand, tilted down 30 degrees
controller_from_sword_tip = (np.array([0.0, 0.0, -0.9]), np.array([1.0, 0, 0, 0]))
world_from_controller = compose(world_from_rig, rig_from_controller)
tip = compose(world_from_controller, controller_from_sword_tip)
print("controller in world:", world_from_controller[0], " sword tip in world:", tip[0])
q_bad = q_mul(q_axis([0, 1, 0], 30), q_axis([1, 0, 0], 40)); q_bad_swapped = q_mul(q_axis([1, 0, 0], 40), q_axis([0, 1, 0], 30))
print("order matters: forward vector", q_rot(q_bad, [0, 0, -1]), "vs", q_rot(q_bad_swapped, [0, 0, -1]))
half = slerp(q_axis([0, 1, 0], 0), q_axis([0, 1, 0], 120), 0.5)
print(f"slerp halfway between 0 and 120 degrees of yaw: {np.degrees(2 * np.arccos(half[0])):.1f} degrees")
```

```text
forward (0,0,-1) after a 90-degree left turn: [-1.  0. -0.]
controller in world: [4.6 1.1 1.8]  sword tip in world: [3.821 0.65  1.8  ]
order matters: forward vector [-0.383  0.643 -0.663] vs [-0.5    0.557 -0.663]
slerp halfway between 0 and 120 degrees of yaw: 60.0 degrees
```

A forward vector turned 90 degrees left points along −X, as expected for a right-handed, Y-up system. The controller's local offset (0.2 m right, 1.1 m up, 0.4 m ahead of the rig origin) is rotated by the rig's yaw before being added, and the sword tip extends 0.9 m along the controller's tilted forward axis. Swapping the order of two rotations gives a different result: rotations don't commute, so always know whether a rotation is in local or parent space.

## Handedness and conventions

- **OpenXR, Unity's XR plug-ins and WebXR**: Y up, −Z forward; OpenXR and WebXR are right-handed, **Unity is left-handed** (+Z forward), so plug-ins convert. **Unreal** is left-handed with Z up and X forward.
- Units: metres in OpenXR, WebXR and Unity; centimetres in Unreal.
- When importing data or porting maths between engines, check handedness, up axis and units first.

## Common mistakes

- **Composing transforms in the wrong order.**
- **Mixing local and world space** (rotating around the world origin instead of the object).
- **Ignoring handedness and units** when moving data between systems.
- **Interpolating Euler angles** (jerky, gimbal lock) instead of slerping quaternions.
- **Not normalising quaternions** after many multiplications.

## Try it

A user holds a virtual torch. Each frame you get the controller's pose in the rig space, and the rig is placed in the world. Write the formula for the torch flame's world position if the flame sits 0.3 m along the controller's forward axis.

Possible answer: flame_world = p_rig + R_rig · (p_ctrl + R_ctrl · (0, 0, −0.3)), where p and R are the positions and rotations (quaternions applied to vectors) of the rig in the world and the controller in the rig; equivalently, world_from_flame = world_from_rig · rig_from_controller · controller_from_flame, with controller_from_flame a pure translation of (0, 0, −0.3).

## Summary

- Poses are rigid transforms between named spaces; compose them as "target from source" chains.
- Quaternions represent rotations compactly, compose by multiplication, avoid gimbal lock and interpolate with slerp.
- Rotation order matters; know each API's handedness, up axis and units.

## Key terms

- **Pose:** Position plus orientation.
- **Reference space:** A coordinate system defined by the XR runtime, such as LOCAL or STAGE.
- **Quaternion:** A four-number representation of 3D rotation.
- **Slerp:** Spherical linear interpolation between rotations.
- **Gimbal lock:** Loss of one rotational degree of freedom with Euler angles.
