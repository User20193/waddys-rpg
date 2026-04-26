# Waddy's RPG

A small top-down 2D fantasy RPG built with Python and [Pygame](https://www.pygame.org/).

This is the **MVP**: one explorable map, a player, basic stats, a wandering slime enemy,
turn-based combat, XP / level-up, an NPC with dialogue, save/load and a main menu.
The plan is to grow this incrementally — each new feature lands in its own pull request.

## Requirements

- Python 3.10 or newer
- A display (the game opens a window — it is not a headless app)

## Install & run

```bash
# 1. Clone the repo
git clone https://github.com/User20193/waddys-rpg.git
cd waddys-rpg

# 2. (Recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the game
python -m game
```

On Linux you may also need SDL2 system libraries (Pygame ships its own on most
distros, but if you hit `libSDL2`-related errors, install:
`sudo apt-get install libsdl2-2.0-0 libsdl2-image-2.0-0 libsdl2-mixer-2.0-0 libsdl2-ttf-2.0-0`).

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
