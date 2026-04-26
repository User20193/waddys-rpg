"""Smoke tests. We use the SDL ``dummy`` driver so no real display is needed.

These tests verify that the game's modules can be imported, the world can be
set up, and the basic stat / save logic works without launching a window.
"""

from __future__ import annotations

import os

# Force a headless SDL driver before pygame is imported anywhere.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame


def _ensure_pygame() -> None:
    """Initialize pygame just enough for sprite/font creation in tests."""
    if not pygame.get_init():
        pygame.init()
    # Some font / surface helpers need a display surface to exist.
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((320, 240))


def test_imports() -> None:
    import game  # noqa: F401
    from game import app, assets, config, save, ui  # noqa: F401
    from game.entities import enemy, npc, player, stats  # noqa: F401
    from game.states import base, combat, dialogue, menu, playing  # noqa: F401
    from game.world import camera, tilemap  # noqa: F401


def test_stats_levelup() -> None:
    from game.entities.stats import Stats

    s = Stats()
    assert s.level == 1
    assert s.xp_to_next() == 20
    levels = s.gain_xp(25)
    assert levels == 1
    assert s.level == 2
    assert s.hp == s.max_hp


def test_take_damage_and_defend() -> None:
    from game.entities.stats import Stats

    s = Stats()
    base = s.hp
    dealt = s.take_damage(10)
    assert s.hp == base - dealt
    assert dealt == 10

    s2 = Stats()
    dealt_def = s2.take_damage(10, defending=True)
    assert dealt_def < 10
    assert dealt_def >= 1


def test_tilemap_loads_and_collides() -> None:
    _ensure_pygame()
    from game.world.tilemap import Tilemap

    t = Tilemap.default()
    assert t.w_tiles > 0 and t.h_tiles > 0
    # The map border is solid (trees).
    assert t.is_solid_at_pixel(4, 4)
    # Path tiles are not solid.
    assert not t.is_solid_at_pixel(20 * 32, 14 * 32)


def test_save_roundtrip(tmp_path, monkeypatch) -> None:
    from game import save as savefile

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    # ``save_path`` is computed from env at call time.
    assert not savefile.has_save()
    payload = {"player": {"stats": {"level": 3, "xp": 5}}, "defeated": [[1, 2]]}
    savefile.write_save(payload)
    assert savefile.has_save()
    loaded = savefile.read_save()
    assert loaded == payload


def test_app_one_frame() -> None:
    """Construct the App, advance one no-op frame, and quit cleanly."""
    _ensure_pygame()
    from game.app import App

    app = App()
    # Replace the menu with a do-nothing state so the headless test exits fast.
    top = app._states[-1]  # type: ignore[attr-defined]
    top.draw(app.screen)
    pygame.display.flip()
    app.quit()
    pygame.quit()
