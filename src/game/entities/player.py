"""The player character: position, facing, stats, movement with collision."""

from __future__ import annotations

import pygame

from game import assets
from game import config as C
from game.entities.stats import Stats


class Player:
    def __init__(self, x: float, y: float, stats: Stats | None = None) -> None:
        self.pos = pygame.Vector2(x, y)
        self.facing = "down"
        # Hitbox is slightly smaller than the tile so the player can walk between trees.
        self.hitbox_size = (C.TILE_SIZE - 8, C.TILE_SIZE - 10)
        self.stats = stats or Stats()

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

    def update(self, dt: float, keys, tilemap) -> None:
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        if dx == 0 and dy == 0:
            return

        # Update facing.
        if abs(dx) > abs(dy):
            self.facing = "right" if dx > 0 else "left"
        else:
            self.facing = "down" if dy > 0 else "up"

        # Normalize so diagonals aren't faster.
        length = (dx * dx + dy * dy) ** 0.5
        nx, ny = dx / length, dy / length
        step = C.PLAYER_SPEED * dt

        # Move axis-by-axis so we can slide along walls.
        new_pos = pygame.Vector2(self.pos)
        new_pos.x += nx * step
        if not tilemap.rect_collides(_rect_at(new_pos.x, new_pos.y, self.hitbox_size)):
            self.pos.x = new_pos.x
        new_pos.y = self.pos.y + ny * step
        if not tilemap.rect_collides(_rect_at(self.pos.x, new_pos.y, self.hitbox_size)):
            self.pos.y = new_pos.y

        # Clamp inside world bounds.
        self.pos.x = max(C.TILE_SIZE, min(self.pos.x, tilemap.world_w - C.TILE_SIZE))
        self.pos.y = max(C.TILE_SIZE, min(self.pos.y, tilemap.world_h - C.TILE_SIZE))

    def draw(self, surface: pygame.Surface, camera) -> None:
        sprite = assets.player_sprite(self.facing)
        rect = camera.apply(self.draw_rect)
        surface.blit(sprite, rect)


def _rect_at(cx: float, cy: float, size: tuple[int, int]) -> pygame.Rect:
    w, h = size
    r = pygame.Rect(0, 0, w, h)
    r.center = (int(cx), int(cy) + 4)
    return r
