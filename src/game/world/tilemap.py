"""Tilemap: a 2D grid of tile codes with per-tile collision and rendering."""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from game import assets
from game import config as C

# Tile codes (single ASCII chars to make ``MAP_LAYOUT`` readable).
GRASS = "."
GRASS_ALT = ","
PATH = "p"
TREE = "T"
WATER = "~"
FLOWER = "*"
HOUSE_WALL = "#"
HOUSE_ROOF = "R"
HOUSE_DOOR = "D"

SOLID_TILES = frozenset({TREE, WATER, HOUSE_WALL, HOUSE_ROOF})


# A 40x30 hand-built map. Path through the middle, a small house with a roof,
# a pond on the west side and a forest border. Player spawns near the path.
MAP_LAYOUT: list[str] = [
    "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    "T.....................................T",
    "T...,.....,..*..............,.........T",
    "T..*...,..............,...............T",
    "T...........RRRR......................T",
    "T...........R##R............,.........T",
    "T...........R#D#......*...............T",
    "T...........####......................T",
    "T.........,......,....................T",
    "T..,..................................T",
    "T............ppppppppppp..............T",
    "T~~..........p.........p..............T",
    "T~~~.........p.........p.....,..*.....T",
    "T~~~~........p.........p..............T",
    "T~~~.........p.........p..............T",
    "T~~..........p.........p..............T",
    "T............p.........p..............T",
    "T............p.........p..............T",
    "T............ppppppppppp....,.........T",
    "T..........,..........................T",
    "T...,.................................T",
    "T..............,...,.....*............T",
    "T.........*...........,..........*....T",
    "T..,..................................T",
    "T..............,......................T",
    "T....,...........,................,...T",
    "T..........*..........................T",
    "T................,....,...............T",
    "T.....................................T",
    "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
]


@dataclass
class Tilemap:
    grid: list[list[str]]
    w_tiles: int
    h_tiles: int

    @classmethod
    def default(cls) -> Tilemap:
        rows = MAP_LAYOUT
        h = len(rows)
        w = max(len(r) for r in rows)
        # pad rows to width w, just in case
        grid = [list(r.ljust(w, ".")) for r in rows]
        return cls(grid=grid, w_tiles=w, h_tiles=h)

    @property
    def world_w(self) -> int:
        return self.w_tiles * C.TILE_SIZE

    @property
    def world_h(self) -> int:
        return self.h_tiles * C.TILE_SIZE

    def tile_at(self, tx: int, ty: int) -> str:
        if 0 <= tx < self.w_tiles and 0 <= ty < self.h_tiles:
            return self.grid[ty][tx]
        return TREE  # treat out-of-bounds as solid

    def is_solid_at_pixel(self, x: float, y: float) -> bool:
        tx = int(x // C.TILE_SIZE)
        ty = int(y // C.TILE_SIZE)
        return self.tile_at(tx, ty) in SOLID_TILES

    def rect_collides(self, rect: pygame.Rect) -> bool:
        """Check the four corners of ``rect`` against solid tiles."""
        for px, py in (
            rect.topleft,
            rect.topright,
            (rect.right - 1, rect.bottom - 1),
            (rect.left, rect.bottom - 1),
        ):
            if self.is_solid_at_pixel(px, py):
                return True
        return False

    def draw(self, surface: pygame.Surface, camera) -> None:
        ox, oy = int(camera.offset.x), int(camera.offset.y)
        # only draw tiles that are visible
        x0 = max(0, ox // C.TILE_SIZE)
        y0 = max(0, oy // C.TILE_SIZE)
        x1 = min(self.w_tiles, (ox + C.SCREEN_W) // C.TILE_SIZE + 1)
        y1 = min(self.h_tiles, (oy + C.SCREEN_H) // C.TILE_SIZE + 1)

        for ty in range(y0, y1):
            for tx in range(x0, x1):
                tile = self.grid[ty][tx]
                surf = _tile_surface(tile, tx, ty)
                if surf is not None:
                    surface.blit(surf, (tx * C.TILE_SIZE - ox, ty * C.TILE_SIZE - oy))


def _tile_surface(code: str, tx: int, ty: int) -> pygame.Surface | None:
    if code == GRASS:
        return assets.grass_tile((tx + ty) % 2)
    if code == GRASS_ALT:
        return assets.grass_tile(1)
    if code == PATH:
        return assets.path_tile()
    if code == TREE:
        return assets.tree_tile()
    if code == WATER:
        return assets.water_tile((tx + ty) % 2)
    if code == FLOWER:
        return assets.flower_tile()
    if code == HOUSE_WALL:
        return assets.house_wall_tile()
    if code == HOUSE_ROOF:
        return assets.house_roof_tile()
    if code == HOUSE_DOOR:
        return assets.house_door_tile()
    return assets.grass_tile(0)
