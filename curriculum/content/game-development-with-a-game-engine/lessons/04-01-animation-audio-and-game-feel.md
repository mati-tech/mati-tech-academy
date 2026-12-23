---
title: Animation, audio and game feel
module: 4
position: 1
minutes: 30
objectives:
  - Animate sprites and properties
  - Add sound effects and music
  - Improve game feel with juice
skills: [game-engine-scripting, game-design-production]
sources:
  - title: "Godot docs: AnimationPlayer and AnimationTree"
    url: https://docs.godotengine.org/en/stable/tutorials/animation/introduction.html
  - title: "Godot docs: audio buses"
    url: https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html
  - title: "Godot docs: Tween"
    url: https://docs.godotengine.org/en/stable/classes/class_tween.html
---

## Why this matters

Two games with identical rules can feel completely different: one flat and lifeless, the other punchy and satisfying. The difference is **game feel**: animation, sound, screen shake, particles, small pauses on impact. This polish ("juice") is often what makes players keep playing, and much of it is cheap to add.

## Animation tools in Godot

| Tool | Use |
|---|---|
| `AnimatedSprite2D` + SpriteFrames | Frame-by-frame sprite animations (run, jump, idle) |
| `AnimationPlayer` | Keyframe **any** property over time (position, colour, collision, function calls) |
| `AnimationTree` | Blend and switch animations with state machines and blend spaces |
| `Tween` | Quick animations from code: `create_tween().tween_property(self, "scale", Vector2(1.2, 1.2), 0.1)` |
| `GPUParticles2D` / `CPUParticles2D` | Dust, sparks, explosions, trails |
| Shaders | Flashes, dissolves, outlines, water |

Choose the animation from the character's state:

```gdscript
func update_animation() -> void:
	if not is_on_floor():
		sprite.play("jump" if velocity.y < 0 else "fall")
	elif abs(velocity.x) > 10.0:
		sprite.play("run")
	else:
		sprite.play("idle")
	sprite.flip_h = velocity.x < 0
```

## Easing

Natural motion rarely moves at constant speed. **Easing** functions (ease-in, ease-out, elastic, bounce) make movement feel alive; tweens and AnimationPlayer support them directly (`set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)`).

```python
import math
ease_out_cubic = lambda t: 1 - (1 - t) ** 3
ease_out_back = lambda t: 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2      # overshoots a little
print("t     linear  ease-out  back (overshoot)")
for t in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
    print(f"{t:.1f}   {t:6.2f}  {ease_out_cubic(t):8.2f}  {ease_out_back(t):8.2f}")
```

```text
t     linear  ease-out  back (overshoot)
0.0     0.00      0.00      0.00
0.2     0.20      0.49      0.71
0.4     0.40      0.78      1.03
0.6     0.60      0.94      1.10
0.8     0.80      0.99      1.05
1.0     1.00      1.00      1.00
```

Ease-out starts fast and settles gently, good for UI and pickups; "back" overshoots slightly before settling, giving a playful pop.

## Audio

- **Sound effects** for every meaningful action: jump, land, hit, pickup, UI clicks. Vary pitch slightly (`pitch_scale = randf_range(0.9, 1.1)`) so repeated sounds don't grate.
- **Music** sets mood; loop it seamlessly and crossfade between tracks.
- `AudioStreamPlayer` (non-positional, UI and music), `AudioStreamPlayer2D` (volume and panning by position).
- **Audio buses** (Master, Music, SFX, UI) with separate volume sliders in the options menu, plus effects such as reverb or a low-pass filter when paused.
- Free sources: sfxr-style generators (jsfxr, Bfxr), freesound.org (check licences), or record your own.

## Juice: cheap tricks with big effects

- **Screen shake** on heavy impacts (small, short, decaying).
- **Hit stop**: freeze the game for 50–100 ms when a strong hit lands (`Engine.time_scale` or pausing the two characters).
- **Flash** an enemy white when hit (a shader or `modulate`).
- **Squash and stretch** on jumps and landings.
- **Particles** for dust when landing, sparks when hitting.
- **Knockback** that pushes enemies away from the hit.
- **Sound + visual + vibration** together for important events.

Use these in moderation and offer an option to reduce screen shake and flashing for accessibility.

## Common mistakes

- **Silence**: games without sound feel broken.
- **Too much shake**, causing nausea.
- **Animations that delay control** (a long wind-up before every jump).
- **Hard-coded animation choice** spread across many functions instead of one state-based function.
- **Ignoring accessibility options** for flashing and motion.

## Try it

List four changes that would make a basic sword hit feel more satisfying.

Possible answer: a short hit stop (about 60 ms) when the sword connects; the enemy flashes white and is knocked back; a punchy hit sound with slight pitch variation plus a spark particle; a tiny screen shake for critical hits only.

## Summary

- Use AnimatedSprite2D, AnimationPlayer, AnimationTree, tweens, particles and shaders, choosing animations from state.
- Easing makes motion feel natural; sound effects, music and audio buses complete the feedback.
- Juice such as screen shake, hit stop, flashes, squash and stretch and particles greatly improves feel, used with moderation and accessibility options.

## Key terms

- **Game feel (juice):** The tactile quality of interactions, enhanced by feedback effects.
- **AnimationPlayer:** Godot's keyframe animation node.
- **Tween:** A code-driven interpolation of a property over time.
- **Easing:** Non-linear change of speed in animation.
- **Hit stop:** A brief freeze when a hit lands.
- **Audio bus:** A mixing channel for groups of sounds.
