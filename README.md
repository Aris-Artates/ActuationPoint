# ACTUATION POINT

A cyberpunk infiltration typing game that trains a 46-key **Corne** split
keyboard running **Dvorak** with GACS home-row mods and NAV / SYM / FN thumb
layers.

You are an infiltration robot hacking a corporate mainframe. Security
constructs — drones, ICE walls, stealth sentries, warden bosses — descend
toward your firewall, each carrying a payload. Type the payload (letters,
symbols, modifier chords, arrows, F-keys) to destroy them before they breach
the line.

![phases](https://img.shields.io/badge/levels-62-00e5ff) ![payloads](https://img.shields.io/badge/payloads-503-ff2e88)

## Run it

```
pip install pygame        # Python <= 3.13
pip install pygame-ce     # Python >= 3.14 (classic pygame has no wheels yet)
python ghost_protocol.py
```

No other dependencies, no asset files — fonts fall back to pygame's default
and all sounds are synthesized at startup.

## How it plays

- The **first keystroke** of a payload locks the nearest matching enemy
  (closest to your firewall). Input keeps routing to it until the payload
  completes.
- A **wrong keystroke** flashes red, breaks your combo, and resets that
  enemy's progress — the lock holds so you can retry immediately.
- **Backspace** releases the lock manually. **Esc** pauses.
- Score = per-token points × a combo multiplier (up to ×5) + kill bonuses
  scaled by payload size and level speed.
- Enemies that reach the firewall drain your hull. Zero hull = traced.
- Progress (unlocks + best accuracy/WPM/score per level) saves to
  `actuation_save.json` and resumes automatically.

## Curriculum

62 levels across three phases, each mapped to the physical keymap:

1. **Alpha Core** — home-row anchors finger-pair by finger-pair, then top
   and bottom row reaches, then full-keyboard words and sentences.
2. **Programmer's Layer** — every SYM-layer symbol solo, bracket pairs,
   multi-symbol operators, then real code lines.
3. **Nav, Chords & Utility** — home-row-mod chords (Ctrl/GUI/Alt) as ICE
   breakers, NAV-layer arrows, a crosshair **sniper minigame**, the FN-layer
   numpad and F-keys, and multi-stage boss gauntlets mixing everything.

Gate levels (`1.7d`, `2.5c`, `3.6c`) require a minimum accuracy to pass.

## Hardware assumption

The game listens **only to OS-level keyboard output**. Your firmware does the
layer switching — when you hold the SYM thumb key and tap the A-position, the
game just sees `(`. Chords are read via real modifier state
(`pygame.key.get_mods()`), so home-row mods work exactly as they do in your
editor. No layers are simulated in software; any keyboard can technically
play, but the drills mirror the Corne/Dvorak keymap.

> **Heads-up for 3.1c / 3.1d:** the OS may intercept GUI/Alt chords
> (Win+V, Alt+Tab...). The game auto-pauses when it loses focus.

## Module map

| File | Responsibility |
| --- | --- |
| `ghost_protocol.py` | `Game`: main loop, scene state machine, targeting/lock logic |
| `curriculum.py` | pure data — every level and payload pool, zero game logic |
| `input_handler.py` | pygame events → canonical tokens; payload tokenizer |
| `enemies.py` | `Enemy` subclasses + `EnemyManager` (spawning, movement, breaches) |
| `renderer.py` | all drawing: enemies, HUD, effects, menus |
| `levels.py` | progression, per-level stats, JSON save |
| `audio.py` | procedural square-wave beeps (silent fallback) |
