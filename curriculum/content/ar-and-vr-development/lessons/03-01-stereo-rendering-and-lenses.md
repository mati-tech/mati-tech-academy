---
title: Stereo rendering and lenses
module: 3
position: 1
minutes: 45
objectives:
  - Build per-eye view and projection matrices
  - Explain lens distortion correction
  - Handle interpupillary distance
skills: [xr-tracking-rendering]
sources:
  - title: "Khronos: OpenXR specification, view configurations and XrFovf"
    url: https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html#view_configurations
  - title: "W3C: WebXR Device API, XRView"
    url: https://www.w3.org/TR/webxr/#xrview-interface
  - title: "LaValle: Virtual Reality, chapters 4 and 7 (optics and rendering)"
    url: https://lavalle.pl/vr/
---

## Why this matters

A headset shows each eye its own image from a slightly different viewpoint, through lenses that magnify a small display to fill your view. To look right, every frame must be rendered with each eye's exact position and field of view, and pre-distorted to cancel the lens distortion. Engines and runtimes do most of this for you, but when you write shaders, custom cameras, post-processing or WebXR code, you work with per-eye matrices directly, and mistakes show up as eye strain, wrong scale or double vision.

## Per-eye views

The runtime gives, for each eye and each frame:

- a **pose** (position and orientation) in a reference space: the eyes are separated by the **interpupillary distance** (IPD), typically around 54–72 mm in adults;
- a **field of view** as four angles (left, right, up, down), usually **asymmetric**: each eye sees more to the outside than toward the nose.

You build a **view matrix** (the inverse of the eye pose) and an **off-axis projection matrix** from the four angles. Never assume a symmetric frustum or a fixed IPD.

## Matrices and disparity

The example builds per-eye matrices from an OpenXR-style field of view, projects a point at different distances into both eyes, and computes the horizontal **disparity** between the two images, which is what the brain turns into depth:

```python
import numpy as np
def projection(fov, near=0.05, far=100.0):                     # OpenXR XrFovf-style: angles in radians, left/down negative
    l, r, u, d = (np.tan(a) for a in fov)
    m = np.zeros((4, 4))
    m[0, 0], m[0, 2] = 2 / (r - l), (r + l) / (r - l)
    m[1, 1], m[1, 2] = 2 / (u - d), (u + d) / (u - d)
    m[2, 2], m[2, 3] = -(far + near) / (far - near), -2 * far * near / (far - near)
    m[3, 2] = -1
    return m
def view(eye_pos):                                              # eyes looking along -Z, no head rotation for simplicity
    v = np.eye(4); v[:3, 3] = -np.asarray(eye_pos); return v
deg = np.radians
fov_left = (deg(-52), deg(44), deg(48), deg(-50)); fov_right = (deg(-44), deg(52), deg(48), deg(-50))
width = 2064                                                    # pixels per eye
for ipd in (0.058, 0.064, 0.070):
    eyes = [(-ipd / 2, 1.6, 0), (ipd / 2, 1.6, 0)]
    out = []
    for dist in (0.5, 2.0, 10.0):
        point = np.array([0, 1.6, -dist, 1.0]); xs = []
        for eye, fov in zip(eyes, (fov_left, fov_right)):
            clip = projection(fov) @ view(eye) @ point
            xs.append((clip[0] / clip[3] + 1) / 2 * width)       # pixel column in that eye's image
        out.append(f"{dist:4.1f} m: {xs[0] - xs[1]:6.1f} px")
    print(f"IPD {ipd * 1000:.0f} mm -> disparity " + ", ".join(out))
print("point straight ahead lands right of centre in the left eye:", f"{(projection(fov_left) @ view((-0.032, 1.6, 0)) @ [0, 1.6, -2, 1])[0] > 0}")
```

```text
IPD 58 mm -> disparity  0.5 m:  395.5 px,  2.0 m:  315.5 px, 10.0 m:  294.2 px
IPD 64 mm -> disparity  0.5 m:  406.5 px,  2.0 m:  318.2 px, 10.0 m:  294.7 px
IPD 70 mm -> disparity  0.5 m:  417.5 px,  2.0 m:  321.0 px, 10.0 m:  295.3 px
point straight ahead lands right of centre in the left eye: True
```

Disparity is larger for near points and for wider IPDs, and approaches a fixed offset of about 294 pixels for distant points (that offset comes from the asymmetric fields of view, not from depth: only the differences between distances carry depth); the asymmetric fields of view shift where "straight ahead" lands in each eye's image, which is why the projection must be off-axis. If an app uses the wrong IPD, the world appears scaled: too small an IPD makes things look bigger and farther, too large makes them look like miniatures. Runtimes report each eye's pose, including the user's IPD setting; use it.

## Lenses and distortion

Headset lenses magnify the display but bend straight lines (**pincushion distortion**) and split colours slightly (**chromatic aberration**). The runtime's compositor applies the inverse (**barrel**) distortion to your rendered image, per colour channel, so the image looks correct through the lens. This happens after your app submits its frames, so you usually don't implement it, but you should:

- render at the **recommended resolution** (higher than the display in the centre, because distortion correction stretches the centre);
- keep important content near the centre, where lenses are sharpest;
- know that "pancake" lenses (thinner, folded optical path) have less distortion but lose brightness.

## Rendering twice, efficiently

Rendering the scene twice doubles CPU and GPU work. Engines use **single-pass instanced** or **multiview** rendering: draw calls are submitted once and the GPU renders both eyes, with per-eye matrices selected in the shader by view index. In shaders, always use the engine's per-eye matrices (for example `UNITY_MATRIX_VP` with stereo macros, or `gl_ViewID_OVR` in multiview).

## Common mistakes

- **Symmetric frustums** or fixed IPD assumptions.
- **Screen-space effects** that ignore the eye index (bloom or vignettes misaligned between eyes).
- **Rendering below recommended resolution** without care, causing blur.
- **UI rendered differently in each eye** (only in one eye, or at wrong depth).
- **Ignoring the runtime's view poses** in custom cameras.

## Try it

A WebXR developer renders the scene once with a single camera and shows the same image to both eyes. What will users see, and how should it be fixed?

Possible answer: with identical images for both eyes there is no disparity, so the world looks flat (like a giant screen) and objects at different depths lose stereo depth cues; it can also cause discomfort because vergence and other cues conflict. Fix it by looping over the `views` of each `XRViewerPose`, setting the viewport for each view from the `XRWebGLLayer`, and rendering with each view's `transform.inverse.matrix` as the view matrix and `projectionMatrix` as the projection (or using a library such as three.js or Babylon.js that does this).

## Summary

- Each eye needs its own view (from the eye pose, including IPD) and off-axis projection (from asymmetric FOV angles).
- Disparity between eye images encodes depth; wrong IPD changes the perceived scale of the world.
- Compositors correct lens distortion and chromatic aberration; apps render at recommended resolution and use single-pass or multiview stereo.

## Key terms

- **IPD:** Interpupillary distance, the distance between the pupils.
- **Off-axis projection:** A projection with an asymmetric frustum.
- **Disparity:** The difference in position of a point between left and right images.
- **Barrel distortion:** Pre-distortion that cancels a lens's pincushion distortion.
- **Multiview:** Rendering both eyes in one pass on the GPU.
