---
title: Performance and optimisation
module: 6
position: 1
minutes: 30
objectives:
  - Profile a Godot game
  - Reduce draw calls and physics cost
  - Use object pooling
skills: [gameplay-programming]
sources:
  - title: "Godot docs: performance"
    url: https://docs.godotengine.org/en/stable/tutorials/performance/index.html
  - title: "Godot docs: the profiler"
    url: https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html
  - title: "Game Programming Patterns: Object Pool"
    url: https://gameprogrammingpatterns.com/object-pool.html
---

## Why this matters

At 60 FPS the game has about **16.7 ms** to do everything each frame; at 120 FPS, about 8.3 ms. Miss the budget and the game stutters, which players notice immediately, especially on phones and older laptops. Optimising well means measuring first and fixing what's actually slow.

## Measure first

- **Monitors** (Debugger → Monitors): FPS, frame time, process and physics time, draw calls, object and node counts, memory.
- **Profiler** (Debugger → Profiler): time per function and per script, frame by frame.
- **Visual profiler**: GPU and CPU time per rendering stage.
- Test on your **weakest target device** in an exported release build, not just the editor.

Look for spikes (single slow frames, often from loading or garbage) as well as the average.

## Common costs and fixes

| Problem | Fix |
|---|---|
| Thousands of nodes processing every frame | Disable processing when off-screen or idle (`set_process(false)`, `VisibleOnScreenNotifier2D`/`VisibleOnScreenEnabler2D`) |
| Many draw calls | Use texture atlases and TileMaps; batching works best with the same texture and material |
| Expensive physics | Simple shapes, fewer bodies, careful layers and masks, sleeping rigid bodies |
| Pathfinding every frame | Recompute on a timer or when targets move (lesson 4.3) |
| Spawning and freeing many objects (bullets, particles) | **Object pooling** |
| Loading hitches | Preload, or load in the background with `ResourceLoader.load_threaded_request()` |
| Slow scripts in hot loops | Static typing, avoiding repeated `get_node`, moving heavy work to C# or GDExtension if needed |
| Huge textures | Compress (VRAM compression), use appropriate sizes, mipmaps for 3D |

## Object pooling

Creating and freeing nodes costs time and can cause stutters when hundreds of bullets appear. A **pool** creates objects once and reuses them: "free" becomes "hide and return to the pool".

```python
import time

class Bullet:
    def __init__(self): self.active, self.data = False, [0.0] * 50    # stand-in for a node with properties

def without_pool(n):
    for _ in range(n):
        b = Bullet(); b.active = True                                   # create every time
        del b

class Pool:
    def __init__(self, size): self.free = [Bullet() for _ in range(size)]
    def get(self):
        b = self.free.pop() if self.free else Bullet()
        b.active = True; return b
    def release(self, b):
        b.active = False; self.free.append(b)

def with_pool(n, pool):
    for _ in range(n):
        b = pool.get(); pool.release(b)

n = 200_000
t = time.perf_counter(); without_pool(n); t1 = time.perf_counter() - t
pool = Pool(64)
t = time.perf_counter(); with_pool(n, pool); t2 = time.perf_counter() - t
print(f"create/free {n:,} bullets: {t1 * 1000:.0f} ms; with a pool: {t2 * 1000:.0f} ms ({t1 / t2:.1f}× faster here)")
print(f"objects created by the pool: {len(pool.free)}")
```

```text
create/free 200,000 bullets: 40 ms; with a pool: 17 ms (2.4× faster here)
objects created by the pool: 64
```

The exact ratio depends on the machine (and Python isn't GDScript), but the principle holds and the gain is usually larger for engine nodes, which also have to enter and leave the scene tree. In Godot, a pool hides a node (`visible = false`, disable processing and collision) instead of `queue_free()`, and resets it when reused.

## Budgets and targets

Decide target platforms and frame rates early (60 FPS on mid-range Android, for example), set budgets (max enemies on screen, particle counts), and check performance regularly during development rather than at the end.

## Common mistakes

- **Optimising without profiling.**
- **Testing only in the editor** on a powerful PC.
- **Every node running `_process`** even when nothing changes.
- **Premature micro-optimisation** that makes code hard to change.
- **Ignoring frame-time spikes** because the average FPS looks fine.

## Try it

A bullet-hell game drops from 60 to 35 FPS when 800 bullets are on screen. List what you'd check, in order.

Possible answer: (1) the profiler: is time in scripts, physics or rendering? (2) if scripts: are 800 bullets each running `_physics_process` with untyped code or `get_node` calls? Move logic to a manager or use typed code; (3) if physics: use simple circle shapes, layers so bullets don't check each other, or switch to manual distance checks; (4) if rendering: are bullets sharing one texture and material for batching? (5) pool the bullets to avoid spawn and free costs.

## Summary

- Each frame has a fixed time budget; measure with monitors and the profiler on target hardware in release builds.
- Reduce work from idle nodes, draw calls, physics, pathfinding, loading and hot-loop scripts.
- Pool frequently spawned objects, set budgets early and watch for spikes as well as averages.

## Key terms

- **Frame budget:** Time available per frame (16.7 ms at 60 FPS).
- **Profiler:** A tool showing where time is spent.
- **Draw call:** A request to the GPU to draw something.
- **Batching:** Combining draws that share textures and materials.
- **Object pool:** Reusing objects instead of creating and destroying them.
