---
title: OpenXR and game engines
module: 4
position: 1
minutes: 40
objectives:
  - Explain the OpenXR application lifecycle
  - Set up an XR project in an engine
  - Use actions for portable input
skills: [xr-application-development]
sources:
  - title: "Khronos: OpenXR specification, session lifecycle"
    url: https://registry.khronos.org/OpenXR/specs/1.1/html/xrspec.html#session-lifecycle
  - title: "Unity manual: XR (OpenXR plug-in and XR Interaction Toolkit)"
    url: https://docs.unity3d.com/Manual/XR.html
  - title: "Godot documentation: Setting up XR"
    url: https://docs.godotengine.org/en/stable/tutorials/xr/setting_up_xr.html
---

## Why this matters

Before OpenXR, every headset vendor had its own SDK, and apps had to be ported again and again. **OpenXR**, a Khronos standard released in 2019, gives one API across most PC and standalone headsets and many AR devices; Unity, Unreal and Godot all build on it. Even if you work only in an engine, knowing the OpenXR concepts (instances, sessions, the frame loop, reference spaces, actions) explains engine settings and helps you debug "works on one headset, not on another" problems.

## OpenXR in brief

- **Instance**: your app's connection to the OpenXR runtime (provided by the headset vendor or platform), with enabled **extensions** (hand tracking, passthrough, anchors).
- **System**: the device (a head-mounted display).
- **Session**: a running XR experience tied to a graphics API (Vulkan, Direct3D, OpenGL ES, Metal via layers).
- **Frame loop**: `xrWaitFrame` (wait until the runtime wants a frame; get predicted display time), `xrBeginFrame`, render each view into **swapchain** images, `xrEndFrame` (submit **composition layers**: the projection layer plus optional quad layers for crisp UI or video).
- **Spaces**: reference spaces (VIEW, LOCAL, STAGE) and action spaces for controllers.
- **Actions**: abstract inputs ("grab", "teleport", "menu") with suggested bindings per **interaction profile** (each controller type).

## The session lifecycle

The runtime drives your session through states, and your app must react: start rendering only when SYNCHRONIZED or later, accept input only when FOCUSED, release resources when STOPPING. The example simulates a typical sequence of events (start, the user opens the system menu, takes the headset off, quits) and the app's correct responses:

```python
transitions = {"IDLE": ["READY"], "READY": ["SYNCHRONIZED"], "SYNCHRONIZED": ["VISIBLE", "STOPPING"],
               "VISIBLE": ["FOCUSED", "SYNCHRONIZED"], "FOCUSED": ["VISIBLE"], "STOPPING": ["IDLE", "EXITING"], "EXITING": []}
actions = {"READY": "call xrBeginSession, start the frame loop", "SYNCHRONIZED": "run the frame loop, submit no visible layers",
           "VISIBLE": "render frames, pause input-driven gameplay", "FOCUSED": "render and process input",
           "STOPPING": "call xrEndSession, stop the frame loop", "IDLE": "wait", "EXITING": "destroy the session and exit"}
events = ["READY", "SYNCHRONIZED", "VISIBLE", "FOCUSED",     # app starts
          "VISIBLE",                                         # user opens the system menu: input goes to the runtime
          "FOCUSED",                                         # menu closed
          "VISIBLE", "SYNCHRONIZED",                         # headset taken off (proximity sensor)
          "VISIBLE", "FOCUSED",                              # put back on
          "VISIBLE", "SYNCHRONIZED", "STOPPING", "EXITING"]  # user quits from the system menu
state = "IDLE"
for new in events:
    assert new in transitions[state], f"invalid transition {state} -> {new}"
    print(f"{state:>12} -> {new:<12} {actions[new]}")
    state = new
bindings = {"/interaction_profiles/khr/simple_controller": {"grab": "/user/hand/right/input/select/click"},
            "/interaction_profiles/oculus/touch_controller": {"grab": "/user/hand/right/input/squeeze/value"},
            "/interaction_profiles/valve/index_controller": {"grab": "/user/hand/right/input/squeeze/force"},
            "/interaction_profiles/ext/hand_interaction_ext": {"grab": "/user/hand/right/input/grasp_ext/value"}}
print("\nthe game code asks only for the 'grab' action; the runtime maps it per device:")
for profile, b in bindings.items(): print(f"  {profile.split('/')[-1]:24} grab -> {b['grab']}")
```

```text
        IDLE -> READY        call xrBeginSession, start the frame loop
       READY -> SYNCHRONIZED run the frame loop, submit no visible layers
SYNCHRONIZED -> VISIBLE      render frames, pause input-driven gameplay
     VISIBLE -> FOCUSED      render and process input
     FOCUSED -> VISIBLE      render frames, pause input-driven gameplay
     VISIBLE -> FOCUSED      render and process input
     FOCUSED -> VISIBLE      render frames, pause input-driven gameplay
     VISIBLE -> SYNCHRONIZED run the frame loop, submit no visible layers
SYNCHRONIZED -> VISIBLE      render frames, pause input-driven gameplay
     VISIBLE -> FOCUSED      render and process input
     FOCUSED -> VISIBLE      render frames, pause input-driven gameplay
     VISIBLE -> SYNCHRONIZED run the frame loop, submit no visible layers
SYNCHRONIZED -> STOPPING     call xrEndSession, stop the frame loop
    STOPPING -> EXITING      destroy the session and exit

the game code asks only for the 'grab' action; the runtime maps it per device:
  simple_controller        grab -> /user/hand/right/input/select/click
  touch_controller         grab -> /user/hand/right/input/squeeze/value
  index_controller         grab -> /user/hand/right/input/squeeze/force
  hand_interaction_ext     grab -> /user/hand/right/input/grasp_ext/value
```

Every transition is valid in this simplified model of the specification's lifecycle, and the app does something different in each state: for example, when the user opens the system menu, the session drops from FOCUSED to VISIBLE and the game must pause input-driven actions (but keep rendering). Because input is expressed as actions with suggested bindings, the same game code works on controllers it was never tested with, and runtimes can remap bindings (some let users rebind actions themselves).

## Setting up in an engine

- **Unity**: install the XR Plug-in Management and OpenXR packages; enable the interaction profiles and features (hand tracking, passthrough) you need; use the XR Interaction Toolkit for rigs, interactors and locomotion; build for Android (standalone headsets) or Windows (PC VR). visionOS uses Unity's PolySpatial or its own pipeline.
- **Unreal**: enable the OpenXR plug-in and, for Meta devices, the vendor plug-in; use the VR template; configure enhanced input mappings.
- **Godot**: enable OpenXR in project settings; use XROrigin3D, XRCamera3D and XRController3D nodes; the Godot XR Tools add-on provides interactions.
- **WebXR**: no install for users; build with three.js, Babylon.js or A-Frame (lesson 4.3).

Turn on the settings that matter for performance: single-pass instanced or multiview rendering, foveation, the correct colour space, target refresh rate, and Android texture compression (ASTC).

## Common mistakes

- **Hard-coding controller buttons** instead of actions.
- **Ignoring session state changes** (gameplay continues while the system menu is open).
- **Using vendor-only SDKs** when an OpenXR extension exists.
- **Forgetting required extensions** and failing on devices that lack them.
- **Wrong project settings** (multi-pass rendering, desktop texture formats on Android).

## Try it

Your VR game works on one brand of headset but crashes on start-up on another that also supports OpenXR. What would you check?

Possible answer: check which OpenXR extensions the app requires and whether the second runtime supports them (enumerate them with the runtime's tools or `xrEnumerateInstanceExtensionProperties`), making optional features (hand tracking, passthrough) degrade gracefully; check the graphics API and swapchain formats the runtime supports; check that interaction profiles for its controllers are enabled; read the runtime's logs and validation layer output; and test with the OpenXR conformance-tested runtime's debugging tools.

## Summary

- OpenXR is the cross-vendor XR API: instance, system, session, frame loop with swapchains and layers, spaces and actions.
- Apps must follow the session lifecycle: render from SYNCHRONIZED, take input when FOCUSED, clean up when STOPPING.
- Actions with per-profile bindings make input portable; engines wrap OpenXR with rigs, interactors and settings.

## Key terms

- **OpenXR runtime:** The vendor-provided implementation of OpenXR on a device.
- **Swapchain:** A set of images the app renders into and the runtime displays.
- **Composition layer:** An image submitted to the compositor (projection, quad, cylinder).
- **Interaction profile:** A description of a controller type's inputs for binding.
- **Extension:** An optional OpenXR feature enabled at instance creation.
