---
title: Final check
module: 6
position: 3
minutes: 40
objectives:
  - Review the main ideas of the whole course
  - Plan an XR project
  - Show the course outcomes in a final quiz
skills: [xr-spatial-foundations, xr-tracking-rendering, xr-application-development]
sources:
  - title: "Khronos: OpenXR specification"
    url: https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html
  - title: "W3C: WebXR Device API"
    url: https://www.w3.org/TR/webxr/
  - title: "LaValle: Virtual Reality (free online book)"
    url: https://lavalle.pl/vr/
---

## Why this matters

You've followed XR from human perception to shipped applications: the reality–virtuality continuum, comfort, poses and quaternions, tracking and pose estimation, mapping and anchors, input, stereo rendering, frame budgets, occlusion and lighting, OpenXR and engines, VR and AR building blocks, spatial design, accessibility, testing, a real deployment, and privacy and safety. This lesson ties them into a project plan and ends with the final quiz.

## The course in one page

| Module | Key ideas |
|---|---|
| 1. Foundations | AR, MR and VR on Milgram's continuum; pixels per degree; depth cues, latency, vergence–accommodation and comfort; poses, spaces and quaternions |
| 2. Tracking | Inside-out visual-inertial tracking; PnP pose from markers; SLAM, RANSAC planes and anchors; controllers, hands, gaze; 1€ filter and hysteresis |
| 3. Rendering | Per-eye views, off-axis projections, IPD and disparity; frame budgets, reprojection, foveation and p99; occlusion with depth, light estimation and shadows |
| 4. Building | OpenXR lifecycle and actions; locomotion, teleport arcs, throwing; hit tests, reticles, WebXR and tracking states |
| 5. Design and quality | Angular sizing, UI placement and Fitts' law; accessibility and contrast; simulators, replay tests and performance gates |
| 6. Practice | Measured AR work instructions; motion data as biometrics, privacy by design, physical and social safety |

## Worked example: a project plan

**Situation:** a city museum wants a mixed-reality experience in which visitors see a lost medieval market square reconstructed around them, in groups of up to 10, in a 10 × 10 m gallery.

1. **Goals and users**: 10-minute experience, ages 10+, first-time XR users, visitors with wheelchairs; measures: completion, comfort ratings, learning quiz, throughput per hour.
2. **Devices**: passthrough headsets in a managed fleet (kiosk mode, MDM), hand tracking plus simple pinch; seated alternative and a tablet version for those who can't wear headsets.
3. **Tracking and sharing**: shared spatial anchors so all visitors see the market in the same place; relocalisation at the start; boundaries matching the gallery walls.
4. **Content and rendering**: walking-only (no artificial locomotion), world-locked guide characters with captions, contact shadows, occlusion for other visitors, foveated rendering, 90 Hz target with performance gates.
5. **Interaction and accessibility**: large angular targets, voice-over in several languages, captions with speaker direction, reachable interactions at seated height.
6. **Safety and privacy**: passthrough always on, staff supervision, hygiene process, no camera recording, no motion telemetry beyond anonymous aggregate frame-time and completion data.
7. **Testing**: simulator and replay tests, on-device performance scenes, pilot weekends with comfort questionnaires and observation.

## Common mistakes

- **Starting with a device or engine** before users and goals.
- **Ignoring comfort and performance** until late.
- **Designing for one body type** and one input method.
- **Collecting sensitive data by default.**
- **No measurement** of whether the experience achieves its goal.

## Try it

In six lines, plan a VR training app for forklift drivers.

Possible answer: (1) goals: hazard awareness and correct procedures before real practice, measured by scenario scores and later real-world incidents; (2) device: standalone headset with controllers mapped to a physical seat and steering prop for presence and comfort (seated, cockpit frame reduces sickness); (3) content: warehouse scenarios (blind corners, pedestrians, overloaded pallets) with realistic scale; (4) comfort: fixed cockpit, smooth but slow vehicle motion matched to user control, vignette option; (5) accessibility and language options, instructor dashboard; (6) testing with drivers and trainers, performance gates on the device, privacy-respecting result storage.

## Where to go next

- Courses here: Game Development with a Game Engine, Computer Graphics and Rendering, Computer Vision, Linear Algebra for Computing, C# Programming.
- Practice: build a WebXR scene with three.js; complete the Unity XR Interaction Toolkit samples or Godot XR Tools demos; take part in an XR game jam; build an AR Foundation app with image tracking.
- Reading: *Virtual Reality* (LaValle, free online), the OpenXR and WebXR specifications, platform design guidelines (visionOS, Meta Horizon, Android XR), the W3C XR Accessibility User Requirements.

## Summary

- XR combines tracking, world understanding, stereo rendering at high frame rates and spatial interaction, with human comfort as a hard constraint.
- OpenXR, engines and WebXR provide portable building blocks; good apps respect angular sizes, accessibility and tracking states.
- Successful projects measure comfort, performance and outcomes, and protect users' privacy and safety.

## Key terms

- **Shared anchor:** An anchor several devices resolve to the same physical place.
- **Kiosk mode:** Locking a device to one app for public use.
- **Presence:** The feeling of being in a virtual place.
- **Throughput:** Visitors served per hour.
- **MDM:** Mobile device management for device fleets.
