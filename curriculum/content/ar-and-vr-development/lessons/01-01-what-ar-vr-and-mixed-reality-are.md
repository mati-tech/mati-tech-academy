---
title: What AR, VR and mixed reality are
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Distinguish AR, VR and mixed reality
  - Describe the parts of an XR system
  - Recognise current devices and uses
skills: [xr-spatial-foundations]
sources:
  - title: "Milgram and Kishino: A taxonomy of mixed reality visual displays (1994)"
    url: https://search.ieice.org/bin/summary.php?id=e77-d_12_1321
  - title: "Khronos: OpenXR overview"
    url: https://www.khronos.org/openxr/
  - title: "LaValle: Virtual Reality (free online book)"
    url: https://lavalle.pl/vr/
---

## Why this matters

Extended reality (XR) is the umbrella for technologies that blend digital content with what we see and hear: **virtual reality** (VR) replaces your surroundings, **augmented reality** (AR) adds content to them, and **mixed reality** (MR) lets virtual objects understand and interact with the real space. XR is used for training surgeons and pilots, guiding factory workers, visualising buildings before they're built, therapy, education and games. Building for it is different from building for screens: the user's body is the controller, the display is millimetres from their eyes, and mistakes cause real discomfort.

## The reality–virtuality continuum

Milgram and Kishino (1994) described a continuum from the real environment to a fully virtual one:

- **Real environment**: no digital content.
- **Augmented reality**: mostly real, with virtual content added (phone AR, smart glasses, navigation overlays).
- **Augmented virtuality**: mostly virtual, with real elements brought in (your real hands or desk shown in VR).
- **Virtual environment**: fully virtual (VR games, simulators).

"Mixed reality" covers the middle. Today's headsets often do both: VR headsets with colour **passthrough** cameras show the real room and place virtual objects in it (video see-through), while **optical see-through** glasses overlay light on a direct view of the world.

## The parts of an XR system

1. **Tracking**: where the head, hands and controllers are (position and orientation, six degrees of freedom, "6DoF"), from cameras and inertial sensors.
2. **Understanding the world**: planes, meshes, depth, anchors, lighting (AR and MR).
3. **Rendering**: two views (one per eye) at high frame rates, corrected for lenses.
4. **Display and optics**: screens and lenses, or waveguides in glasses.
5. **Input**: controllers, hand tracking, eye tracking, voice.
6. **Audio**: spatial sound that seems to come from objects.
7. **Runtime and APIs**: OpenXR, ARKit, ARCore, WebXR, used through engines such as Unity, Unreal and Godot.

## How sharp is the picture?

Visual sharpness in XR is measured in **pixels per degree** (PPD): how many display pixels cover one degree of your field of view. Normal 20/20 vision resolves about one arcminute, which corresponds to about 60 PPD. The example compares illustrative headsets with a phone held at arm's length:

```python
import math
devices = [("headset A", 1832, 97), ("headset B", 2064, 104), ("headset C (high-end)", 3660, 100),
           ("AR glasses", 1920, 46)]                              # horizontal pixels per eye, horizontal field of view in degrees
for name, px, fov in devices:
    print(f"{name:22} {px / fov:5.1f} pixels per degree")
phone_px, phone_width_cm, distance_cm = 2556, 14.7, 40             # a phone held in landscape at 40 cm (illustrative)
phone_fov = 2 * math.degrees(math.atan(phone_width_cm / 2 / distance_cm))
print(f"{'phone at 40 cm':22} {phone_px / phone_fov:5.1f} pixels per degree over a {phone_fov:.1f} degree view")
print("20/20 vision resolves about 60 pixels per degree")
```

```text
headset A               18.9 pixels per degree
headset B               19.8 pixels per degree
headset C (high-end)    36.6 pixels per degree
AR glasses              41.7 pixels per degree
phone at 40 cm         122.7 pixels per degree over a 20.8 degree view
20/20 vision resolves about 60 pixels per degree
```

Consumer VR headsets spread their pixels over a very wide field of view, so text needs to be larger than on a phone, which packs many pixels into a small part of your view. AR glasses with narrow fields of view can be sharper but show content only in a small window. These trade-offs (field of view, sharpness, weight, battery, cost) shape every design decision in XR.

## Where XR is used

- **Training and simulation**: flight, surgery, safety drills; practising rare or dangerous situations.
- **Industry**: remote assistance, step-by-step work instructions, design reviews at full scale.
- **Healthcare**: rehabilitation, exposure therapy, surgical planning.
- **Retail and architecture**: placing furniture in your room, walking through unbuilt buildings.
- **Education, entertainment and social spaces.**

## Common mistakes

- **Porting a flat app into a headset** without rethinking interaction.
- **Ignoring comfort and frame rate** (lessons 1.2 and 3.2).
- **Small text designed for monitors.**
- **Choosing a device before the use case.**
- **Assuming everyone can use XR the same way** (accessibility, lesson 5.2).

## Try it

A museum wants visitors to see how a ruined temple originally looked. Would you choose AR on phones, a VR headset station or mixed reality headsets? Explain.

Possible answer: AR on visitors' own phones (or loaned tablets) at the ruin itself: it overlays the reconstruction on the real stones, needs no hygiene management or supervision, scales to many visitors and works outdoors; a VR station could add an immersive "walk through the temple in its time" experience indoors for a few visitors at a time; MR headsets offer the best blend but are expensive, need staff and struggle in bright sunlight.

## Summary

- XR spans AR (adding to reality), MR (virtual content that interacts with real space) and VR (replacing reality), along Milgram's continuum.
- XR systems combine tracking, world understanding, stereo rendering, optics, input, spatial audio and runtimes such as OpenXR.
- Pixels per degree, field of view and comfort constrain design; choose devices from the use case.

## Key terms

- **XR:** Extended reality, the umbrella for AR, MR and VR.
- **6DoF:** Six degrees of freedom: three for position, three for orientation.
- **Passthrough:** Showing the real world through headset cameras.
- **Optical see-through:** Displays that overlay light on a direct view of the world.
- **Pixels per degree:** Display pixels per degree of visual field.
