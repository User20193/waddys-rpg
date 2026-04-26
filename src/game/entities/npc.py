"""A friendly NPC with a static dialogue."""

from __future__ import annotations

import pygame

from game import assets
from game import config as C


class NPC:
    def __init__(self, x: float, y: float, *, name: str, lines: list[str]) -> None:
        self.pos = pygame.Vector2(x, y)
        self.name = name
        self.lines = lines

    @property
    def rect(self) -> pygame.Rect:
        r = pygame.Rect(0, 0, C.TILE_SIZE - 8, C.TILE_SIZE - 10)
        r.center = (int(self.pos.x), int(self.pos.y) + 4)
        return r

    @property
    def draw_rect(self) -> pygame.Rect:
        r = pygame.Rect(0, 0, C.TILE_SIZE, C.TILE_SIZE)
        r.center = (int(self.pos.x), int(self.pos.y))
        return r

    def draw(self, surface: pygame.Surface, camera) -> None:
        surface.blit(assets.npc_sprite(), camera.apply(self.draw_rect))
