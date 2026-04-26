"""Camera that scrolls the world to keep the player centered."""

from __future__ import annotations

import pygame

from game import config as C


class Camera:
    def __init__(self, world_w: int, world_h: int) -> None:
        self.world_w = world_w
        self.world_h = world_h
        self.offset = pygame.Vector2(0, 0)

    def follow(self, target_rect: pygame.Rect) -> None:
        cx = target_rect.centerx - C.SCREEN_W // 2
        cy = target_rect.centery - C.SCREEN_H // 2
        cx = max(0, min(cx, self.world_w - C.SCREEN_W))
        cy = max(0, min(cy, self.world_h - C.SCREEN_H))
        self.offset.update(cx, cy)

    def apply(self, rect: pygame.Rect) -> pygame.Rect:
        return rect.move(-int(self.offset.x), -int(self.offset.y))

    def apply_pos(self, x: float, y: float) -> tuple[int, int]:
        return int(x - self.offset.x), int(y - self.offset.y)
