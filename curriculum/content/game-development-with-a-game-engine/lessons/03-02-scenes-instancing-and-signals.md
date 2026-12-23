---
title: Scenes, instancing and signals
module: 3
position: 2
minutes: 30
objectives:
  - Instance scenes at runtime
  - Connect and emit signals
  - Use groups and autoloads
skills: [game-engine-scripting]
sources:
  - title: "Godot docs: using signals"
    url: https://docs.godotengine.org/en/stable/getting_started/step_by_step/signals.html
  - title: "Godot docs: singletons (autoload)"
    url: https://docs.godotengine.org/en/stable/tutorials/scripting/singletons_autoload.html
  - title: "Game Programming Patterns: Observer"
    url: https://gameprogrammingpatterns.com/observer.html
---

## Why this matters

As a game grows, objects need to talk: the player dies and the HUD, music and game-over screen must react; an enemy spawns bullets; a door opens when a switch is pressed. If every object reaches directly into others, the code becomes a tangle where changing one scene breaks five. Godot's **signals**, **instancing** and **groups** keep objects loosely coupled.

## Instancing at runtime

Load a scene once, then create instances when needed:

```gdscript
const BULLET := preload("res://weapons/bullet.tscn")

func shoot() -> void:
	var bullet := BULLET.instantiate()
	bullet.global_position = $Muzzle.global_position
	bullet.rotation = rotation
	get_tree().current_scene.add_child(bullet)    # add to the level, not the player, so it doesn't move with them
```

`preload` loads at compile time; `load` at runtime (for paths chosen dynamically). Spawners, enemy waves, particle effects, pickups and levels all use this.

## Signals: "something happened"

A **signal** is an event an object emits; any number of other objects can **connect** to it. The emitter doesn't know or care who's listening (the observer pattern).

```gdscript
# player.gd
signal health_changed(new_health: int)
signal died

func take_damage(amount: int) -> void:
	health -= amount
	health_changed.emit(health)
	if health <= 0:
		died.emit()

# level.gd
func _ready() -> void:
	$Player.health_changed.connect($HUD.update_health)
	$Player.died.connect(_on_player_died)

func _on_player_died() -> void:
	$GameOverScreen.show()
	get_tree().paused = true
```

Built-in nodes have signals too: `Button.pressed`, `Timer.timeout`, `Area2D.body_entered`, `AnimationPlayer.animation_finished`. You can connect them in the editor (Node dock) or in code.

The idea in plain Python:

```python
class Signal:
    def __init__(self): self._callbacks = []
    def connect(self, fn): self._callbacks.append(fn)
    def emit(self, *args):
        for fn in self._callbacks: fn(*args)

class Player:
    def __init__(self):
        self.health, self.health_changed, self.died = 3, Signal(), Signal()
    def take_damage(self, n):
        self.health -= n
        self.health_changed.emit(self.health)
        if self.health <= 0: self.died.emit()

player = Player()
player.health_changed.connect(lambda h: print(f"HUD: hearts = {'♥' * max(h, 0)}"))
player.health_changed.connect(lambda h: print("Audio: play 'hurt'") if h > 0 else None)
player.died.connect(lambda: print("Game: show game over screen"))
for _ in range(3): player.take_damage(1)
```

```text
HUD: hearts = ♥♥
Audio: play 'hurt'
HUD: hearts = ♥
Audio: play 'hurt'
HUD: hearts = 
Game: show game over screen
```

The player knows nothing about the HUD, audio or game-over logic, so each can change independently.

A useful rule: **call down, signal up**. Parents may call methods on their children (they own them); children notify parents and siblings with signals.

## Groups

Add nodes to **groups** (Node dock → Groups, or `add_to_group("enemies")`) to find or affect many at once: `get_tree().get_nodes_in_group("enemies")`, or `get_tree().call_group("enemies", "freeze")` for a bomb that stuns everything.

## Autoloads

An **autoload** (singleton) is a scene or script loaded once and available everywhere by name (Project Settings → Globals). Use it for genuinely global things: game state and progress (`GameState.coins`), settings, audio management, scene transitions, or a global **event bus** (`Events.player_died.emit()`). Don't put everything there: too many globals recreate the tangle.

## Common mistakes

- **Long `get_node("../../..")` paths** to reach other scenes.
- **Adding bullets as children of the player**, so they move with the player.
- **Connecting signals repeatedly** (for example every time a scene is re-entered) and getting duplicate calls.
- **Using autoloads as a dumping ground.**
- **Forgetting to disconnect** or to free listeners, leaving calls to freed objects.

## Try it

Design how a switch opens a door elsewhere in the level without the switch knowing about the door.

Possible answer: give the switch a `signal toggled(on: bool)` emitted when the player activates it. The level script (which owns both) connects `$Switch.toggled` to `$Door.set_open` in `_ready`. Any number of doors, lights or traps can connect to the same switch without changing its code.

## Summary

- Instance scenes at runtime with preload/load and instantiate, adding them to the right parent.
- Signals let objects announce events to any listeners; "call down, signal up" keeps scenes decoupled.
- Groups act on many nodes; autoloads hold truly global state and events, used sparingly.

## Key terms

- **Instantiate:** Create a node tree from a scene resource.
- **Signal:** An event a node emits for connected listeners.
- **Observer pattern:** Objects subscribe to events from a subject.
- **Group:** A named set of nodes.
- **Autoload:** A globally available singleton node.
- **Event bus:** A global object relaying game-wide signals.
