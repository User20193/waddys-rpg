"""The main menu: New Game / Continue / Quit."""

from __future__ import annotations

import pygame

from game import config as C
from game import save as savefile
from game import ui


class MenuState:
    def __init__(self, app) -> None:
        self.app = app
        self.done = False
        self._build_options()
        self.selected = 0

    def _build_options(self) -> None:
        self.options: list[tuple[str, str]] = [("new", "New Game")]
        if savefile.has_save():
            self.options.insert(0, ("continue", "Continue"))
        self.options.append(("quit", "Quit"))

    def enter(self) -> None:
        self._build_options()
        self.selected = 0

    def exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                self._activate()
            elif event.key == pygame.K_ESCAPE:
                self.app.quit()

    def _activate(self) -> None:
        action, _ = self.options[self.selected]
        if action == "quit":
            self.app.quit()
        elif action == "new":
            from game.states.playing import PlayingState

            self.app.replace(PlayingState(self.app, new_game=True))
        elif action == "continue":
            from game.states.playing import PlayingState

            self.app.replace(PlayingState(self.app, new_game=False))

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((25, 25, 40))
        # decorative title "stars"
        for i in range(40):
            x = (i * 73) % C.SCREEN_W
            y = (i * 41) % (C.SCREEN_H // 2)
            pygame.draw.circle(surface, (60, 60, 90), (x, y), 1)

        ui.draw_text(
            surface,
            "Waddy's RPG",
            (C.SCREEN_W // 2, 140),
            color=C.YELLOW,
            size=56,
            bold=True,
            centered=True,
        )
        ui.draw_text(
            surface,
            "a tiny fantasy adventure",
            (C.SCREEN_W // 2, 190),
            color=C.LIGHT_GRAY,
            size=18,
            centered=True,
        )

        for i, (_, label) in enumerate(self.options):
            color = C.WHITE if i == self.selected else C.LIGHT_GRAY
            prefix = "> " if i == self.selected else "  "
            ui.draw_text(
                surface,
                f"{prefix}{label}",
                (C.SCREEN_W // 2, 320 + i * 40),
                color=color,
                size=28,
                bold=(i == self.selected),
                centered=True,
            )

        ui.draw_text(
            surface,
            "↑/↓ select   Enter confirm   Esc quit",
            (C.SCREEN_W // 2, C.SCREEN_H - 30),
            color=C.GRAY,
            size=14,
            centered=True,
        )
