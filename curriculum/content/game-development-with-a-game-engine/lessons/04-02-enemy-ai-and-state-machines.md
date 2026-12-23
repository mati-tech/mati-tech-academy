---
title: Enemy AI and state machines
module: 4
position: 2
minutes: 30
objectives:
  - Model behaviour with finite state machines
  - Implement patrol, chase and attack
  - Keep AI fair and readable
skills: [gameplay-programming]
sources:
  - title: "Game Programming Patterns: State"
    url: https://gameprogrammingpatterns.com/state.html
  - title: "Godot docs: RayCast2D"
    url: https://docs.godotengine.org/en/stable/classes/class_raycast2d.html
---

## Why this matters

Enemies make games interesting, and their behaviour shapes difficulty and fun. Most game AI isn't clever machine learning: it's carefully designed **states** with clear transitions, tuned so players can read and outplay them. A **finite state machine** (FSM) keeps that logic organised instead of a tangle of nested ifs.

## Finite state machines

An enemy is always in exactly one **state** (patrol, chase, attack, hurt, dead), and **transitions** move it between states when conditions are met:

```text
           sees player              in range
  PATROL ─────────────▶ CHASE ──────────────▶ ATTACK
    ▲                    │  ▲                   │
    │  lost player 3 s   │  └───────────────────┘
    └────────────────────┘     out of range
  any state ── hit ──▶ HURT ── 0.3 s ──▶ CHASE        health 0 ──▶ DEAD
```

In GDScript, a simple FSM uses an enum and `match`:

```gdscript
enum State { PATROL, CHASE, ATTACK, HURT, DEAD }
var state := State.PATROL

func _physics_process(delta: float) -> void:
	match state:
		State.PATROL:
			patrol(delta)
			if can_see_player():
				change_state(State.CHASE)
		State.CHASE:
			chase(delta)
			if distance_to_player() < attack_range:
				change_state(State.ATTACK)
			elif time_since_seen > 3.0:
				change_state(State.PATROL)
		State.ATTACK:
			velocity = Vector2.ZERO
			if not $AnimationPlayer.is_playing():
				change_state(State.CHASE)
	move_and_slide()

func change_state(new_state: State) -> void:
	state = new_state
	match new_state:                     # "enter" actions in one place
		State.ATTACK: $AnimationPlayer.play("attack")
		State.CHASE: $Alert.show()
```

For larger AI, use a **state node pattern** (each state a child node with `enter`, `exit`, `physics_update`), Godot's `AnimationTree` state machine for animation, **behaviour trees** (add-ons such as LimboAI or Beehave), or **utility AI** (score actions, pick the best).

A simulation of the FSM over time:

```python
def step(state, dist, sees, timer, dt=0.25):
    if state == "PATROL" and sees: return "CHASE", 0.0
    if state == "CHASE":
        if dist < 40: return "ATTACK", 0.0
        timer = 0.0 if sees else timer + dt
        if timer > 3.0: return "PATROL", 0.0
    if state == "ATTACK" and dist >= 40: return "CHASE", 0.0
    return state, timer

timeline = [(300, False), (250, True), (180, True), (90, True), (35, True), (30, True), (60, True)] + [(200, False)] * 14
state, timer, log = "PATROL", 0.0, []
for t, (dist, sees) in enumerate(timeline):
    new, timer = step(state, dist, sees, timer)
    if new != state:
        log.append(f"t={t * 0.25:.2f}s {state}->{new} (dist {dist}, sees player: {sees})")
    state = new
print("\n".join(log))
```

```text
t=0.25s PATROL->CHASE (dist 250, sees player: True)
t=1.00s CHASE->ATTACK (dist 35, sees player: True)
t=1.50s ATTACK->CHASE (dist 60, sees player: True)
t=4.75s CHASE->PATROL (dist 200, sees player: False)
```

## Senses

- **Distance**: `global_position.distance_to(player.global_position)`.
- **Vision cone**: the dot product of facing and direction to the player (lesson 2.2).
- **Line of sight**: a `RayCast2D` (or `PhysicsDirectSpaceState2D.intersect_ray`) towards the player, masked to walls, to check nothing blocks the view.
- **Hearing**: noise events within a radius (footsteps, gunshots) via signals.

## Fair, readable AI

Players enjoy AI they can **understand and outplay**:

- **Telegraph** attacks: a wind-up animation, a flash, a sound before the hit.
- Give **reaction delays** (0.2–0.5 s) instead of perfect instant responses.
- Limit how many enemies attack at once (an attack token system).
- Make states visible: an "!" when the enemy notices you, a "?" when it loses you.
- Tune by playtesting, not by making AI "smarter".

## Common mistakes

- **Giant if-else blocks** instead of explicit states.
- **Transitions scattered** across the code with no single `change_state`.
- **Omniscient enemies** that track the player through walls.
- **No telegraphing**, making damage feel random.
- **Every enemy attacking at the same time.**

## Try it

Design states and transitions for a turret that scans left and right, locks on when it sees the player, fires every second, and returns to scanning after losing sight for 2 seconds.

Possible answer: states SCAN (rotate back and forth), LOCK (track the player for 0.5 s with a red laser as a telegraph), FIRE (shoot once, then a 1 s cooldown, staying locked while visible), SEARCH (keep facing the last known position). Transitions: SCAN → LOCK when the line-of-sight raycast hits the player inside the cone; LOCK → FIRE after 0.5 s; FIRE → LOCK while visible; any → SEARCH when sight is lost; SEARCH → SCAN after 2 s without seeing the player.

## Summary

- Finite state machines organise AI into states and transitions, with enter and exit actions in one place.
- Give enemies senses: distance, vision cones and line-of-sight raycasts; scale up with state nodes, behaviour trees or utility AI.
- Make AI fair and readable with telegraphs, reaction delays, limited simultaneous attackers and visible state.

## Key terms

- **Finite state machine:** A model with one active state and defined transitions.
- **Transition:** A change from one state to another when a condition is met.
- **Line of sight:** Whether anything blocks the view between two points.
- **Telegraphing:** Signalling an attack before it happens.
- **Behaviour tree:** A hierarchical structure for complex AI decisions.
