"""A wandering slime enemy."""

from __future__ import annotations

import random

import pygame

from game import assets
from game import config as C
from game.entities.stats import Stats


class Slime:
    def __init__(
        self, x: float, y: float, *, level: int = 1, rng: random.Random | None = None
    ) -> None:
        self.pos = pygame.Vector2(x, y)
        self.stats = Stats(
            level=level,
            max_hp=18 + level * 4,
            hp=18 + level * 4,
            max_mp=0,
            mp=0,
            atk=4 + level,
            df=1 + level // 2,
        )
        self.xp_reward = 8 + level * 4
        self._rng = rng or random.Random()
        self._timer = 0.0
        self._dir = pygame.Vector2(0, 0)
        self._speed = 60.0
        self.hitbox_size = (C.TILE_SIZE - 12, C.TILE_SIZE - 14)
        self.alive = True

    @property
    def rect(self) -> pygame.Rect:
        w, h = self.hitbox_size
        r = pygame.Rect(0, 0, w, h)
        r.center = (int(self.pos.x), int(self.pos.y) + 4)
        return r

    @property
    def draw_rect(self) -> pygame.Rect:
        r = pygame.Rect(0, 0, C.TILE_SIZE, C.TILE_SIZE)
        r.center = (int(self.pos.x), int(self.pos.y))
        return r

    def update(self, dt: float, tilemap) -> None:
        if not self.alive:
            return
        self._timer -= dt
        if self._timer <= 0:
            self._timer = self._rng.uniform(0.7, 2.0)
            choice = self._rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1), (0, 0), (0, 0)])
            self._dir.update(*choice)

        if self._dir.length_squared() == 0:
            return
        step = self._speed * dt
        new_x = self.pos.x + self._dir.x * step
        if not tilemap.rect_collides(_rect_at(new_x, self.pos.y, self.hitbox_size)):
            self.pos.x = new_x
        else:
            self._dir.x = 0
        new_y = self.pos.y + self._dir.y * step
        if not tilemap.rect_collides(_rect_at(self.pos.x, new_y, self.hitbox_size)):
            self.pos.y = new_y
        else:
            self._dir.y = 0

    def draw(self, surface: pygame.Surface, camera) -> None:
        if not self.alive:
            return
        surface.blit(assets.slime_sprite(), camera.apply(self.draw_rect))


def _rect_at(cx: float, cy: float, size: tuple[int, int]) -> pygame.Rect:
    w, h = size
    r = pygame.Rect(0, 0, w, h)
    r.center = (int(cx), int(cy) + 4)
    return r
