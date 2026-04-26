"""Programmatic asset generation.

We don't bundle external art for the MVP — all sprites are drawn from primitives
into ``pygame.Surface`` objects on first access and cached. This keeps the repo
small and means the game has no external asset dependencies.
"""

from __future__ import annotations

import random
from functools import cache

import pygame

from game import config as C

# --- Tile surfaces ----------------------------------------------------------


@cache
def grass_tile(variant: int = 0) -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE))
    base = C.TILE_GRASS if variant % 2 == 0 else C.TILE_GRASS_ALT
    s.fill(base)
    rng = random.Random(variant + 1)
    for _ in range(8):
        x = rng.randrange(C.TILE_SIZE)
        y = rng.randrange(C.TILE_SIZE)
        shade = (max(base[0] - 15, 0), max(base[1] - 15, 0), max(base[2] - 15, 0))
        s.set_at((x, y), shade)
    return s


@cache
def path_tile() -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE))
    s.fill(C.TILE_PATH)
    rng = random.Random(42)
    for _ in range(10):
        x = rng.randrange(C.TILE_SIZE)
        y = rng.randrange(C.TILE_SIZE)
        s.set_at((x, y), (180, 160, 110))
    return s


@cache
def water_tile(variant: int = 0) -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE))
    base = C.TILE_WATER if variant % 2 == 0 else C.TILE_WATER_ALT
    s.fill(base)
    for i in range(0, C.TILE_SIZE, 6):
        pygame.draw.line(
            s, (130, 180, 230), (0, i + (variant % 2) * 3), (C.TILE_SIZE, i + (variant % 2) * 3), 1
        )
    return s


@cache
def tree_tile() -> pygame.Surface:
    s = grass_tile(0).copy()
    # trunk
    trunk = pygame.Rect(C.TILE_SIZE // 2 - 3, C.TILE_SIZE - 12, 6, 12)
    pygame.draw.rect(s, C.TILE_TREE_TRUNK, trunk)
    # leaves
    pygame.draw.circle(
        s, C.TILE_TREE_LEAF, (C.TILE_SIZE // 2, C.TILE_SIZE // 2 - 2), C.TILE_SIZE // 2 - 4
    )
    pygame.draw.circle(
        s, (60, 130, 70), (C.TILE_SIZE // 2 - 4, C.TILE_SIZE // 2 - 4), C.TILE_SIZE // 4
    )
    return s


@cache
def flower_tile() -> pygame.Surface:
    s = grass_tile(1).copy()
    cx, cy = C.TILE_SIZE // 2, C.TILE_SIZE // 2
    pygame.draw.circle(s, C.TILE_FLOWER, (cx, cy), 3)
    pygame.draw.circle(s, C.YELLOW, (cx, cy), 1)
    return s


@cache
def house_wall_tile() -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE))
    s.fill(C.TILE_HOUSE_WALL)
    # plank lines
    for y in range(0, C.TILE_SIZE, 8):
        pygame.draw.line(s, (130, 90, 60), (0, y), (C.TILE_SIZE, y), 1)
    return s


@cache
def house_roof_tile() -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE))
    s.fill(C.TILE_HOUSE_ROOF)
    for y in range(0, C.TILE_SIZE, 6):
        pygame.draw.line(s, (100, 30, 30), (0, y), (C.TILE_SIZE, y), 1)
    return s


@cache
def house_door_tile() -> pygame.Surface:
    s = house_wall_tile().copy()
    door = pygame.Rect(C.TILE_SIZE // 2 - 6, C.TILE_SIZE // 2 - 8, 12, 18)
    pygame.draw.rect(s, C.TILE_HOUSE_DOOR, door)
    pygame.draw.circle(s, C.YELLOW, (door.right - 3, door.centery), 1)
    return s


# --- Entity sprites ---------------------------------------------------------


@cache
def player_sprite(facing: str = "down") -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE), pygame.SRCALPHA)
    body = pygame.Rect(6, 8, C.TILE_SIZE - 12, C.TILE_SIZE - 14)
    pygame.draw.rect(s, (60, 100, 200), body, border_radius=4)
    pygame.draw.rect(s, (40, 70, 150), body, 2, border_radius=4)
    # head
    pygame.draw.circle(s, (255, 220, 180), (C.TILE_SIZE // 2, 8), 6)
    pygame.draw.circle(s, (90, 60, 30), (C.TILE_SIZE // 2, 5), 6, 0)
    # facing indicator (eyes)
    cx, cy = C.TILE_SIZE // 2, 8
    if facing == "down":
        pygame.draw.circle(s, C.BLACK, (cx - 2, cy + 1), 1)
        pygame.draw.circle(s, C.BLACK, (cx + 2, cy + 1), 1)
    elif facing == "up":
        pygame.draw.circle(s, C.BLACK, (cx - 2, cy - 2), 1)
        pygame.draw.circle(s, C.BLACK, (cx + 2, cy - 2), 1)
    elif facing == "left":
        pygame.draw.circle(s, C.BLACK, (cx - 3, cy), 1)
    elif facing == "right":
        pygame.draw.circle(s, C.BLACK, (cx + 3, cy), 1)
    return s


@cache
def slime_sprite() -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (180, 60, 60), (4, 12, C.TILE_SIZE - 8, C.TILE_SIZE - 16))
    pygame.draw.ellipse(s, (140, 30, 30), (4, 12, C.TILE_SIZE - 8, C.TILE_SIZE - 16), 2)
    # eyes
    pygame.draw.circle(s, C.WHITE, (C.TILE_SIZE // 2 - 4, C.TILE_SIZE // 2 + 2), 3)
    pygame.draw.circle(s, C.WHITE, (C.TILE_SIZE // 2 + 4, C.TILE_SIZE // 2 + 2), 3)
    pygame.draw.circle(s, C.BLACK, (C.TILE_SIZE // 2 - 4, C.TILE_SIZE // 2 + 2), 1)
    pygame.draw.circle(s, C.BLACK, (C.TILE_SIZE // 2 + 4, C.TILE_SIZE // 2 + 2), 1)
    return s


@cache
def npc_sprite() -> pygame.Surface:
    s = pygame.Surface((C.TILE_SIZE, C.TILE_SIZE), pygame.SRCALPHA)
    body = pygame.Rect(6, 10, C.TILE_SIZE - 12, C.TILE_SIZE - 14)
    pygame.draw.rect(s, (140, 80, 180), body, border_radius=4)
    pygame.draw.rect(s, (90, 50, 130), body, 2, border_radius=4)
    pygame.draw.circle(s, (255, 220, 180), (C.TILE_SIZE // 2, 10), 6)
    # wizard hat
    pygame.draw.polygon(
        s,
        (60, 30, 90),
        [(C.TILE_SIZE // 2 - 7, 7), (C.TILE_SIZE // 2 + 7, 7), (C.TILE_SIZE // 2, -4)],
    )
    pygame.draw.circle(s, C.YELLOW, (C.TILE_SIZE // 2, -2), 1)
    return s
