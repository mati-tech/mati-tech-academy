---
title: Saving, loading and game state
module: 5
position: 2
minutes: 30
objectives:
  - Save and load data to user files
  - Use resources and JSON
  - Manage global game state
skills: [gameplay-programming]
sources:
  - title: "Godot docs: saving games"
    url: https://docs.godotengine.org/en/stable/tutorials/io/saving_games.html
  - title: "Godot docs: data paths (user://)"
    url: https://docs.godotengine.org/en/stable/tutorials/io/data_paths.html
---

## Why this matters

Players expect progress, settings and high scores to survive closing the game. A save system that corrupts files, breaks after an update or can't load old saves loses players' trust instantly. Designing game state and saving early makes everything else simpler.

## What to save

Separate:

- **Settings**: volume, controls, display (usually a `ConfigFile`, `user://settings.cfg`).
- **Progress**: unlocked levels, collected items, upgrades, statistics.
- **Mid-level state** (only if your design needs it): positions, enemy health, open doors.

Save **data, not nodes**: store the facts needed to rebuild the world (level name, player position, inventory IDs), not entire scene trees.

## Where

`res://` is read-only in exported games. Save under **`user://`**, which maps to a per-user folder (for example `%APPDATA%\Godot\app_userdata\<project>` on Windows, `~/.local/share/godot/app_userdata/<project>` on Linux, app storage on Android).

## Formats

- **JSON** (`JSON.stringify`, `JSON.parse_string`): readable, easy to debug and migrate; numbers come back as floats.
- **Custom Resources** (`ResourceSaver.save`): typed, editor-friendly; but loading `.tres` files can run scripts embedded in them, so don't load resources from untrusted sources (shared saves, downloads).
- **ConfigFile**: INI-style, ideal for settings.
- **Binary** (`FileAccess.store_var`): compact; use `full_objects = false` for safety.

```gdscript
# game_state.gd (autoload)
extends Node
const SAVE_PATH := "user://save.json"
const SAVE_VERSION := 2
var coins := 0
var unlocked_levels: Array[String] = ["level_1"]
var best_times := {}

func save_game() -> void:
	var data := {"version": SAVE_VERSION, "coins": coins, "unlocked": unlocked_levels, "best_times": best_times}
	var tmp := SAVE_PATH + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	f.store_string(JSON.stringify(data))
	f.close()
	DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp), ProjectSettings.globalize_path(SAVE_PATH))

func load_game() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(data) != TYPE_DICTIONARY:
		push_warning("Save file damaged; starting fresh")
		return
	data = migrate(data)
	coins = int(data.get("coins", 0))
	unlocked_levels.assign(data.get("unlocked", ["level_1"]))
	best_times = data.get("best_times", {})
```

Writing to a temporary file and renaming it means a crash mid-save can't destroy the old save.

## Versioning and migration

Games change after release. Store a **version** in every save and migrate old saves step by step:

```python
import json

def migrate(data):
    v = data.get("version", 1)
    if v < 2:                                          # v1 stored a single "level" number
        data["unlocked"] = [f"level_{i}" for i in range(1, data.pop("level", 1) + 1)]
        data.setdefault("best_times", {})
        data["version"] = 2
    return data

old_save = json.loads('{"version": 1, "coins": 140, "level": 3}')
print(json.dumps(migrate(old_save)))
broken = '{"coins": 14'
try:
    json.loads(broken)
except json.JSONDecodeError as e:
    print("damaged save detected:", e.msg, "-> keep the backup and start fresh")
```

```text
{"version": 2, "coins": 140, "unlocked": ["level_1", "level_2", "level_3"], "best_times": {}}
damaged save detected: Expecting ',' delimiter -> keep the backup and start fresh
```

## Global game state

Keep state in a **GameState autoload** (lesson 3.2): levels read from it on load and write to it when things change; the save system serialises it. This keeps levels free of persistence code. For checkpoints, store the checkpoint ID and respawn the player there.

## Common mistakes

- **Saving to `res://`**, which fails in exported games.
- **Saving whole node trees** or loading untrusted resource files.
- **No version number**, so updates break old saves.
- **Writing directly over the only save**, risking corruption on crash.
- **Saving too rarely** (lost progress) or too often (stutter); save at checkpoints, level ends and on quit.

## Try it

Add best completion times per level to the save. Which data structure, when to update it, and how to keep old saves working?

Possible answer: a dictionary `best_times = {"level_1": 42.7}`. When a level is completed, compare the run's time with `best_times.get(level, INF)` and store the smaller, then save. Old saves without the key get an empty dictionary through `data.get("best_times", {})` or a migration that bumps the version.

## Summary

- Save data (settings, progress, needed state), not node trees, under `user://`.
- Use JSON, ConfigFile or safe binary formats; be careful loading resources from untrusted sources; write via a temporary file.
- Version saves and migrate them, and keep game state in an autoload that levels read and write.

## Key terms

- **user://:** Godot's writable per-user data folder.
- **Serialisation:** Converting data to a storable format.
- **Save migration:** Updating old save formats to the current one.
- **Atomic write:** Writing a new file and swapping it in, so saves can't be half-written.
- **ConfigFile:** Godot's INI-style settings format.
