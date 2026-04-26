# Waddy's RPG

A small top-down 2D fantasy RPG built with Python and [Pygame](https://www.pygame.org/).

This is the **MVP**: one explorable map, a player, basic stats, a wandering slime enemy,
turn-based combat, XP / level-up, an NPC with dialogue, save/load and a main menu.
The plan is to grow this incrementally — each new feature lands in its own pull request.

## Requirements

- Python 3.10 or newer
- A display (the game opens a window — it is not a headless app)

## Install & run

The game's source lives in `src/game/`, so the package needs to be installed
into your environment (`pip install -e .`) for `python -m game` to find it.
A plain `pip install -r requirements.txt` is **not enough**.

### Linux / macOS

```bash
git clone https://github.com/User20193/waddys-rpg.git
cd waddys-rpg
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m game
```

On Linux you may also need SDL2 system libraries (Pygame ships its own on most
distros, but if you hit `libSDL2`-related errors, install:
`sudo apt-get install libsdl2-2.0-0 libsdl2-image-2.0-0 libsdl2-mixer-2.0-0 libsdl2-ttf-2.0-0`).

### Windows (cmd or PowerShell)

In **cmd.exe**:

```cmd
git clone https://github.com/User20193/waddys-rpg.git
cd waddys-rpg
python -m venv .venv
.venv\Scripts\activate
pip install -e .
python -m game
```

In **PowerShell** the activate line is `.\.venv\Scripts\Activate.ps1` instead;
everything else is identical. Do **not** use `source` on Windows — it's a
Linux-only command. If `pip install -e .` complains it can't open
`requirements.txt`, you're in the wrong directory — `cd` into the folder that
contains `pyproject.toml`.

## Controls

| Action          | Keys                          |
|-----------------|-------------------------------|
| Move            | `W` `A` `S` `D` or arrow keys |
| Interact / Talk | `E` or `Space`                |
| Confirm / Menu  | `Enter`                       |
| Pause / Back    | `Esc`                         |

In combat use the arrow keys (or `W`/`S`) to pick an action and `Enter` / `Space`
to confirm.

## Project layout

```
src/game/
├── __main__.py        # entry point: `python -m game`
├── app.py             # main loop + state manager
├── config.py          # constants (tile size, colors, balance numbers)
├── assets.py          # programmatic sprite generation (no external art needed)
├── save.py            # JSON save / load
├── ui.py              # HUD, text helpers, dialogue boxes
├── world/             # tilemap & camera
├── entities/          # player, enemy, npc, stats
└── states/            # menu, playing (overworld), combat, dialogue
```

## Roadmap (post-MVP)

- More locations and transitions between them
- Inventory and items (potions, weapons, armor)
- Skills / magic with MP cost
- Quest system
- More enemy types and a boss
- Sound effects and music
- Better art (real tileset and animations)
- Settings (volume, key bindings)

## License

MIT — see headers in source files.
