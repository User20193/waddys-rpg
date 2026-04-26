"""Game-wide constants: screen geometry, colors, balance numbers."""

from __future__ import annotations

# --- Window / rendering -----------------------------------------------------

TITLE = "Waddy's RPG"
TILE_SIZE = 32
TILES_X = 30
TILES_Y = 20
SCREEN_W = TILE_SIZE * TILES_X  # 960
SCREEN_H = TILE_SIZE * TILES_Y  # 640
FPS = 60

# --- World ------------------------------------------------------------------

MAP_W = 40
MAP_H = 30

# --- Player movement --------------------------------------------------------

PLAYER_SPEED = 180  # pixels per second

# --- Combat balance ---------------------------------------------------------

BASE_HP = 30
BASE_MP = 10
BASE_ATK = 6
BASE_DEF = 3
XP_PER_LEVEL = 20  # XP needed for next level = level * XP_PER_LEVEL
DEFEND_DAMAGE_REDUCTION = 0.5

# --- Colors (RGB) -----------------------------------------------------------

# UI palette
BLACK = (15, 15, 20)
WHITE = (240, 240, 235)
GRAY = (90, 90, 100)
LIGHT_GRAY = (180, 180, 190)
RED = (200, 60, 60)
GREEN = (80, 180, 90)
BLUE = (70, 120, 220)
YELLOW = (240, 210, 80)
PURPLE = (160, 90, 200)

# Tile palette
TILE_GRASS = (94, 158, 94)
TILE_GRASS_ALT = (84, 148, 84)
TILE_PATH = (200, 180, 130)
TILE_TREE_LEAF = (40, 110, 50)
TILE_TREE_TRUNK = (90, 60, 30)
TILE_WATER = (70, 130, 200)
TILE_WATER_ALT = (60, 120, 190)
TILE_HOUSE_WALL = (160, 110, 70)
TILE_HOUSE_ROOF = (130, 50, 50)
TILE_HOUSE_DOOR = (80, 50, 30)
TILE_FLOWER = (230, 90, 130)
