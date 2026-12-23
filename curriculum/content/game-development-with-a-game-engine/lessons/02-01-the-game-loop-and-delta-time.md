---
title: The game loop and delta time
module: 2
position: 1
minutes: 30
objectives:
  - Explain the game loop
  - Write frame-rate-independent code with delta
  - Distinguish _process and _physics_process
skills: [gameplay-programming]
sources:
  - title: "Game Programming Patterns: Game Loop"
    url: https://gameprogrammingpatterns.com/game-loop.html
  - title: "Glenn Fiedler: Fix your timestep!"
    url: https://gafferongames.com/post/fix_your_timestep/
  - title: "Godot docs: idle and physics processing"
    url: https://docs.godotengine.org/en/stable/tutorials/scripting/idle_and_physics_processing.html
---

## Why this matters

A game runs in a loop: read input, update the world, draw a frame, repeat, dozens of times a second. If your code assumes a fixed frame rate, the game runs twice as fast on a 120 Hz monitor and in slow motion on a weak laptop. **Delta time** makes movement and timers consistent on every machine.

## The game loop

```text
while game is running:
    process input
    update(delta)      # move things, run AI, check rules
    render()           # draw the current state
```

Godot runs this loop for you and calls your callbacks:

- `_process(delta)`: once per **rendered frame**; delta varies (about 0.0167 s at 60 FPS, 0.0083 s at 120 FPS, longer when the game stutters).
- `_physics_process(delta)`: at a **fixed rate** (60 Hz by default, set in Project Settings → Physics → Common → Physics Ticks per Second); delta is constant. Physics and movement belong here, because fixed steps make physics stable and reproducible.

## Delta time

Express speeds **per second** and multiply by delta:

```gdscript
func _physics_process(delta: float) -> void:
	position.x += speed * delta      # speed in pixels per second
```

A simulation shows why. The same "move right" code runs for one second at different frame rates:

```python
def simulate(fps, use_delta, speed=200.0, per_frame=4.0):
    x, dt = 0.0, 1.0 / fps
    for _ in range(fps):                   # one second of frames
        x += speed * dt if use_delta else per_frame
    return x

for fps in [30, 60, 144]:
    print(f"{fps:3} FPS: per-frame code moved {simulate(fps, False):5.0f} px, delta code moved {simulate(fps, True):5.0f} px")
```

```text
 30 FPS: per-frame code moved   120 px, delta code moved   200 px
 60 FPS: per-frame code moved   240 px, delta code moved   200 px
144 FPS: per-frame code moved   576 px, delta code moved   200 px
```

Per-frame movement depends on the frame rate; delta-based movement covers 200 pixels per second everywhere.

## Fixed timesteps and interpolation

With very variable frame times, large deltas can make objects tunnel through walls or physics explode. That's why physics runs at a fixed step: the engine accumulates real time and runs as many fixed steps as needed. Rendering then draws whatever state is current; Godot 4 can **interpolate** between physics steps (Project Settings → Physics → Common → Physics Interpolation) for smooth visuals on high-refresh screens.

```python
dt_physics = 1 / 60
accumulator, steps = 0.0, 0
frame_times = [0.016, 0.017, 0.050, 0.008, 0.016]      # including one 50 ms hitch
for frame_dt in frame_times:
    accumulator += frame_dt
    while accumulator >= dt_physics:
        steps += 1                                     # one fixed physics step
        accumulator -= dt_physics
print(f"{sum(frame_times) * 1000:.0f} ms of frames -> {steps} fixed physics steps of {dt_physics * 1000:.1f} ms")
```

```text
107 ms of frames -> 6 fixed physics steps of 16.7 ms
```

## Timers and time-based events

- Use `Timer` nodes or `await get_tree().create_timer(seconds).timeout` for delays.
- For your own counters, accumulate delta: `cooldown -= delta; if cooldown <= 0: shoot()`.
- Use `Engine.time_scale` for slow motion (it scales delta for everything).

## Common mistakes

- **Speeds per frame** instead of per second.
- **Movement in `_process`** for physics bodies.
- **Multiplying by delta twice**, or not at all, in velocity and acceleration code (lesson 2.2).
- **Frame-counted timers** ("after 60 frames").
- **Assuming 60 FPS** when testing.

## Try it

A bullet should travel 900 pixels per second and disappear after 1.5 seconds. Write its `_physics_process`.

Possible answer:

```gdscript
var lifetime := 1.5
func _physics_process(delta: float) -> void:
	position += Vector2.RIGHT.rotated(rotation) * 900.0 * delta
	lifetime -= delta
	if lifetime <= 0.0:
		queue_free()
```

## Summary

- Games loop through input, update and render; Godot calls `_process` per frame and `_physics_process` at a fixed rate.
- Multiply per-second speeds by delta so behaviour doesn't depend on frame rate.
- Fixed physics steps keep simulation stable; use delta-based timers and interpolation for smoothness.

## Key terms

- **Game loop:** The repeating cycle of input, update and render.
- **Frame rate (FPS):** Frames rendered per second.
- **Delta time:** Seconds elapsed since the previous update.
- **Fixed timestep:** Updating physics in equal time steps.
- **Physics interpolation:** Smoothing visuals between physics steps.
