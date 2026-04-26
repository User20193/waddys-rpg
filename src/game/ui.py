"""UI helpers: text rendering, dialogue boxes, the in-game HUD."""

from __future__ import annotations

from functools import lru_cache

import pygame

from game import config as C


@lru_cache(maxsize=8)
def get_font(size: int = 18) -> pygame.font.Font:
    return pygame.font.SysFont("dejavusans,arial,sans", size, bold=False)


@lru_cache(maxsize=8)
def get_font_bold(size: int = 22) -> pygame.font.Font:
    return pygame.font.SysFont("dejavusans,arial,sans", size, bold=True)


def draw_text(
    surface: pygame.Surface,
    text: str,
    pos: tuple[int, int],
    *,
    color: tuple[int, int, int] = C.WHITE,
    size: int = 18,
    bold: bool = False,
    centered: bool = False,
    right: bool = False,
) -> pygame.Rect:
    font = get_font_bold(size) if bold else get_font(size)
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if centered:
        rect.center = pos
    elif right:
        rect.topright = pos
    else:
        rect.topleft = pos
    surface.blit(surf, rect)
    return rect


def draw_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    *,
    fill: tuple[int, int, int] = (20, 20, 30),
    border: tuple[int, int, int] = C.LIGHT_GRAY,
    alpha: int = 230,
) -> None:
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    panel.fill((*fill, alpha))
    surface.blit(panel, rect.topleft)
    pygame.draw.rect(surface, border, rect, 2, border_radius=4)


def draw_bar(
    surface: pygame.Surface,
    rect: pygame.Rect,
    value: float,
    maximum: float,
    *,
    color: tuple[int, int, int],
    bg: tuple[int, int, int] = (40, 40, 50),
    border: tuple[int, int, int] = C.BLACK,
) -> None:
    pygame.draw.rect(surface, bg, rect)
    if maximum > 0:
        ratio = max(0.0, min(1.0, value / maximum))
        inner = pygame.Rect(rect.x + 1, rect.y + 1, int((rect.w - 2) * ratio), rect.h - 2)
        if inner.w > 0:
            pygame.draw.rect(surface, color, inner)
    pygame.draw.rect(surface, border, rect, 1)


def draw_hud(surface: pygame.Surface, player_stats) -> None:
    """Top-left HUD: HP / MP bars, level and XP."""
    panel = pygame.Rect(8, 8, 240, 80)
    draw_panel(surface, panel)

    s = player_stats
    draw_text(
        surface, f"Lv {s.level}", (panel.x + 12, panel.y + 8), color=C.YELLOW, size=18, bold=True
    )
    draw_text(
        surface,
        f"XP {s.xp}/{s.xp_to_next()}",
        (panel.right - 12, panel.y + 12),
        color=C.LIGHT_GRAY,
        size=14,
        right=True,
    )

    hp_rect = pygame.Rect(panel.x + 12, panel.y + 34, 150, 12)
    draw_bar(surface, hp_rect, s.hp, s.max_hp, color=C.RED)
    draw_text(
        surface, f"HP {s.hp}/{s.max_hp}", (hp_rect.right + 6, hp_rect.y - 2), color=C.WHITE, size=12
    )

    mp_rect = pygame.Rect(panel.x + 12, panel.y + 54, 150, 12)
    draw_bar(surface, mp_rect, s.mp, s.max_mp, color=C.BLUE)
    draw_text(
        surface, f"MP {s.mp}/{s.max_mp}", (mp_rect.right + 6, mp_rect.y - 2), color=C.WHITE, size=12
    )


def draw_dialogue_box(
    surface: pygame.Surface,
    speaker: str,
    text: str,
    *,
    hint: str = "Press E or Space to continue",
) -> None:
    margin = 24
    box = pygame.Rect(margin, C.SCREEN_H - 160, C.SCREEN_W - 2 * margin, 130)
    draw_panel(surface, box)
    draw_text(surface, speaker, (box.x + 14, box.y + 8), color=C.YELLOW, size=18, bold=True)
    _draw_wrapped(
        surface,
        text,
        pygame.Rect(box.x + 14, box.y + 36, box.w - 28, box.h - 60),
        color=C.WHITE,
        size=18,
    )
    draw_text(
        surface, hint, (box.right - 14, box.bottom - 22), color=C.LIGHT_GRAY, size=14, right=True
    )


def _draw_wrapped(
    surface: pygame.Surface,
    text: str,
    rect: pygame.Rect,
    *,
    color: tuple[int, int, int],
    size: int,
) -> None:
    font = get_font(size)
    line_h = font.get_linesize()
    y = rect.y
    line = ""
    for word in text.split(" "):
        candidate = (line + " " + word).strip()
        if font.size(candidate)[0] <= rect.w:
            line = candidate
        else:
            if line:
                surface.blit(font.render(line, True, color), (rect.x, y))
                y += line_h
                if y + line_h > rect.bottom:
                    return
            line = word
    if line:
        surface.blit(font.render(line, True, color), (rect.x, y))
