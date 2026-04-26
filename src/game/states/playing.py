"""Overworld state: walk around, talk to NPCs, bump into enemies to start combat."""

from __future__ import annotations

import random

import pygame

from game import config as C
from game import save as savefile
from game import ui
from game.entities.enemy import Slime
from game.entities.npc import NPC
from game.entities.player import Player
from game.entities.stats import Stats
from game.world.camera import Camera
from game.world.tilemap import Tilemap

# Initial enemy and NPC placements (in tile coordinates).
ENEMY_SPAWNS: list[tuple[int, int]] = [(20, 5), (28, 9), (8, 22), (33, 21), (22, 25)]
NPC_SPAWN: tuple[int, int] = (14, 8)
NPC_NAME = "Elara the Sage"
NPC_LINES = [
    "Hello, traveler. The forest near the path has grown restless.",
    "Slimes have crawled out of the swamp to the west — be careful.",
    "Defeat them, gain experience, and grow stronger.",
    "Press E or Space to talk to me whenever you wish. Safe travels!",
]


class PlayingState:
    def __init__(self, app, *, new_game: bool) -> None:
        self.app = app
        self.done = False
        self.tilemap = Tilemap.default()
        self.camera = Camera(self.tilemap.world_w, self.tilemap.world_h)
        self._rng = random.Random(1234)
        self.message: tuple[str, float] | None = None
        self._defeated: set[tuple[int, int]] = set()
        self._pending_combat: tuple = ()

        if new_game or not savefile.has_save():
            self._init_new_game()
        else:
            data = savefile.read_save()
            if data is None:
                self._init_new_game()
            else:
                self._load_from(data)

    # --- setup --------------------------------------------------------------

    def _init_new_game(self) -> None:
        spawn_x = 20 * C.TILE_SIZE + C.TILE_SIZE // 2
        spawn_y = 20 * C.TILE_SIZE + C.TILE_SIZE // 2
        self.player = Player(spawn_x, spawn_y, Stats())
        self._spawn_entities()

    def _load_from(self, data: dict) -> None:
        pdata = data.get("player", {})
        x = float(pdata.get("x", 20 * C.TILE_SIZE))
        y = float(pdata.get("y", 20 * C.TILE_SIZE))
        stats = Stats.from_dict(pdata.get("stats", {}))
        self.player = Player(x, y, stats)
        self.player.facing = pdata.get("facing", "down")
        self._defeated = {tuple(t) for t in data.get("defeated", [])}
        self._spawn_entities()

    def _spawn_entities(self) -> None:
        self.enemies: list[Slime] = []
        for tile in ENEMY_SPAWNS:
            if tile in self._defeated:
                continue
            tx, ty = tile
            x = tx * C.TILE_SIZE + C.TILE_SIZE // 2
            y = ty * C.TILE_SIZE + C.TILE_SIZE // 2
            slime = Slime(x, y, level=max(1, self.player.stats.level), rng=self._rng)
            slime.spawn_tile = tile  # type: ignore[attr-defined]
            self.enemies.append(slime)

        nx, ny = NPC_SPAWN
        self.npc = NPC(
            nx * C.TILE_SIZE + C.TILE_SIZE // 2,
            ny * C.TILE_SIZE + C.TILE_SIZE // 2,
            name=NPC_NAME,
            lines=NPC_LINES,
        )

    # --- save ---------------------------------------------------------------

    def _save_now(self) -> None:
        data = {
            "player": {
                "x": self.player.pos.x,
                "y": self.player.pos.y,
                "facing": self.player.facing,
                "stats": self.player.stats.to_dict(),
            },
            "defeated": [list(t) for t in sorted(self._defeated)],
        }
        savefile.write_save(data)
        self._set_message("Game saved.", 1.5)

    # --- events / update / draw --------------------------------------------

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                from game.states.menu import MenuState

                self.app.replace(MenuState(self.app))
            elif event.key in (pygame.K_e, pygame.K_SPACE):
                self._try_interact()
            elif event.key == pygame.K_F5:
                self._save_now()

    def _try_interact(self) -> None:
        if self.player.rect.inflate(20, 20).colliderect(self.npc.rect):
            from game.states.dialogue import DialogueState

            self.app.push(DialogueState(self.app, speaker=self.npc.name, lines=self.npc.lines))

    def update(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        self.player.update(dt, keys, self.tilemap)
        for slime in self.enemies:
            slime.update(dt, self.tilemap)

        # Check for enemy collisions -> start combat.
        for slime in self.enemies:
            if not slime.alive:
                continue
            if self.player.rect.colliderect(slime.rect):
                self._start_combat(slime)
                break

        self.camera.follow(self.player.draw_rect)

        if self.message is not None:
            text, t = self.message
            t -= dt
            self.message = (text, t) if t > 0 else None

    def _start_combat(self, slime: Slime) -> None:
        from game.states.combat import CombatState

        combat = CombatState(self.app, player=self.player, enemy=slime)
        self.app.push(combat)
        self._pending_combat = (combat, slime)

    def _set_message(self, text: str, seconds: float) -> None:
        self.message = (text, seconds)

    def on_resume(self) -> None:
        if not self._pending_combat:
            return
        combat, slime = self._pending_combat
        self._pending_combat = ()

        if combat.outcome == "win":
            tile = getattr(slime, "spawn_tile", None)
            if tile is not None:
                self._defeated.add(tile)
            if slime in self.enemies:
                self.enemies.remove(slime)
            self._save_now()
        elif combat.outcome == "lose":
            from game.states.menu import MenuState

            self.app.replace(MenuState(self.app))
        elif combat.outcome == "flee":
            # Push the player a couple of tiles away so they don't immediately re-collide.
            dx = self.player.pos.x - slime.pos.x
            dy = self.player.pos.y - slime.pos.y
            length = (dx * dx + dy * dy) ** 0.5 or 1.0
            self.player.pos.x += (dx / length) * C.TILE_SIZE * 1.5
            self.player.pos.y += (dy / length) * C.TILE_SIZE * 1.5

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(C.BLACK)
        self.tilemap.draw(surface, self.camera)
        self.npc.draw(surface, self.camera)
        for slime in self.enemies:
            slime.draw(surface, self.camera)
        self.player.draw(surface, self.camera)

        ui.draw_hud(surface, self.player.stats)

        if self.player.rect.inflate(20, 20).colliderect(self.npc.rect):
            ui.draw_text(
                surface,
                "[E] Talk",
                (C.SCREEN_W // 2, C.SCREEN_H - 24),
                color=C.YELLOW,
                size=18,
                bold=True,
                centered=True,
            )

        ui.draw_text(
            surface,
            "WASD move   E talk   F5 save   Esc menu",
            (C.SCREEN_W - 12, 12),
            color=C.LIGHT_GRAY,
            size=14,
            right=True,
        )

        if self.message is not None:
            text, _ = self.message
            ui.draw_text(
                surface,
                text,
                (C.SCREEN_W // 2, 40),
                color=C.YELLOW,
                size=18,
                bold=True,
                centered=True,
            )
