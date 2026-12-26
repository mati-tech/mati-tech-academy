---
title: Testing, profiling and deployment
module: 5
position: 3
minutes: 40
objectives:
  - Test XR apps with simulators and devices
  - Profile performance on target hardware
  - Publish to stores and the web
skills: [xr-application-development]
sources:
  - title: "Meta: Meta XR Simulator"
    url: https://developers.meta.com/horizon/documentation/unity/xrsim-intro/
  - title: "Unity XR Interaction Toolkit: XR Device Simulator"
    url: https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@3.0/manual/xr-device-simulator-overview.html
  - title: "Immersive Web Emulator (WebXR testing in desktop browsers)"
    url: https://github.com/meta-quest/immersive-web-emulator
---

## Why this matters

Testing XR is harder than testing a web page: putting on a headset for every change is slow, interactions depend on body movement, performance depends on the device's temperature, and AR depends on the room. Teams that ship reliable XR apps build a layered testing approach: logic tests without a headset, simulators for fast iteration, recorded input for repeatable scenarios, performance gates on real devices, and structured play-testing with people.

## Layers of testing

1. **Unit tests** for game logic, interaction state machines, maths (poses, hit tests), without any XR runtime.
2. **Simulators**: Meta XR Simulator, Unity's XR Device Simulator, Android XR emulator, the visionOS simulator, the Immersive Web Emulator browser extension for WebXR; move a virtual head and controllers with keyboard and mouse.
3. **Recorded input replay**: record real headset and controller poses (and AR sessions: ARCore's recording and playback, Reality Composer recordings), replay them in automated tests.
4. **Performance tests on target devices**: scripted fly-throughs or replays measuring frame times, run in CI on a device farm or a test headset.
5. **Play-testing**: new and experienced users, comfort questionnaires (such as the Simulator Sickness Questionnaire), accessibility checks.

## Replay and performance gates

The example tests a grab interaction by replaying a recorded hand path (approach, grab, carry, release) through the app's interaction logic, then applies a release gate to frame-time captures from three builds:

```python
import numpy as np
class Grabber:
    def __init__(self, obj_pos, radius=0.08):
        self.obj, self.r, self.held, self.events = np.array(obj_pos, float), radius, False, []
    def update(self, hand, squeeze):
        near = np.linalg.norm(hand - self.obj) < self.r
        if not self.held and squeeze > 0.7 and near: self.held = True; self.events.append("grab")
        elif self.held and squeeze < 0.3: self.held = False; self.events.append("release")
        if self.held: self.obj = hand.copy()
recorded = []                                                    # a recorded session: (hand position, squeeze value) at 90 Hz
for i in range(30): recorded.append(((0.0, 1.0, -0.5 + 0.3 * i / 29), 0.0))             # reach toward the cup
for i in range(5): recorded.append(((0.0, 1.0, -0.2), 0.2 * i))                        # squeeze
for i in range(40): recorded.append(((0.4 * i / 39, 1.0 + 0.2 * i / 39, -0.2), 0.9))   # carry it
for i in range(5): recorded.append(((0.4, 1.2, -0.2), 0.9 - 0.2 * i))                  # let go
def test_grab_and_carry():
    g = Grabber((0.0, 1.0, -0.2))
    for hand, sq in recorded: g.update(np.array(hand), sq)
    assert g.events == ["grab", "release"], g.events
    assert np.allclose(g.obj, (0.4, 1.2, -0.2), atol=0.01), g.obj
    return g.events, g.obj
print("replay test passed:", test_grab_and_carry())
rng = np.random.default_rng(8)
builds = {"1.4.0": rng.gamma(120, 0.065, 5400), "1.5.0-rc1": rng.gamma(120, 0.065, 5400) + (rng.random(5400) < 0.03) * 6,
          "1.5.0-rc2": rng.gamma(120, 0.068, 5400)}
budget = 1000 / 90
for name, ft in builds.items():
    missed, p99 = (ft > budget * 0.95).mean(), np.percentile(ft, 99)
    ok = missed < 0.01 and p99 < budget
    print(f"build {name:10} median {np.median(ft):4.1f} ms, p99 {p99:4.1f} ms, missed {missed:5.2%} -> {'PASS' if ok else 'FAIL'}")
```

```text
replay test passed: (['grab', 'release'], array([ 0.4,  1.2, -0.2]))
build 1.4.0      median  7.8 ms, p99  9.5 ms, missed 0.02% -> PASS
build 1.5.0-rc1  median  7.8 ms, p99 14.3 ms, missed 3.31% -> FAIL
build 1.5.0-rc2  median  8.1 ms, p99 10.0 ms, missed 0.04% -> PASS
```

The replay test confirms that the recorded grab produces exactly one grab and one release and that the cup ends up where the hand let go, without anyone putting on a headset; such tests catch regressions in interaction logic on every commit. The performance gate passes the stable build, fails release candidate 1 (its median looks fine, but periodic spikes push the 99th percentile and missed frames over the limits), and passes candidate 2, whose slightly higher median still leaves headroom.

## Deployment

- **Meta Horizon Store**, **Steam**, **PlayStation VR2**, **Apple App Store (visionOS)**, **Google Play (Android XR)** each have technical requirements (performance, comfort ratings, input support, privacy declarations) and review processes; read them early.
- **Test channels**: release channels for testers (Meta release channels, TestFlight, Steam betas, Play testing tracks).
- **Enterprise**: mobile device management for headset fleets, kiosk modes, offline installs.
- **WebXR**: deploy as a website over HTTPS (required for WebXR); keep downloads small, compress models (glTF with meshopt or Draco, KTX2 textures); provide a non-XR fallback.
- **Telemetry** with consent: crashes, frame-time percentiles, session length, comfort-setting usage.

## Common mistakes

- **Testing only in the headset by hand.**
- **No performance gate**, so regressions ship.
- **Ignoring store requirements** until submission.
- **Huge WebXR downloads** with uncompressed assets.
- **No play-testing with new users.**

## Try it

Design a CI pipeline for a Unity VR app targeting a standalone headset.

Possible answer: on each commit, run edit-mode and play-mode unit tests (interaction logic, maths) headless; build the Android APK with the release settings; on a connected test headset or device farm, install it and run a scripted performance scene and replay tests, collecting frame-time percentiles and missed frames; fail the build if p99 exceeds budget or missed frames exceed 1%, or if APK size grows beyond a limit; publish passing builds to an internal test channel and schedule weekly play-tests with comfort questionnaires.

## Summary

- Layer XR testing: unit tests, simulators, recorded input replay, on-device performance gates and play-testing.
- Gate releases on missed frames and p99 frame time measured on target hardware.
- Each store has technical and comfort requirements; WebXR needs HTTPS, small compressed assets and a fallback.

## Key terms

- **XR simulator:** Software that emulates headset and controller input on a desktop.
- **Input replay:** Re-running recorded poses and inputs for repeatable tests.
- **Performance gate:** An automated check that fails builds exceeding performance limits.
- **Release channel:** A distribution track for testers before public release.
- **glTF:** A standard, efficient 3D asset format for the web and engines.
