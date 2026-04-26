"""A modal dialogue state — pages through a list of lines."""

from __future__ import annotations

import pygame

from game import ui


class DialogueState:
    def __init__(self, app, *, speaker: str, lines: list[str]) -> None:
        self.app = app
        self.speaker = speaker
        self.lines = list(lines)
        self.idx = 0
        self.done = False

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key in (
            pygame.K_e,
            pygame.K_SPACE,
            pygame.K_RETURN,
            pygame.K_ESCAPE,
        ):
            self.idx += 1
            if self.idx >= len(self.lines) or event.key == pygame.K_ESCAPE:
                self.done = True

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        # Render the previous (overworld) state underneath, then dim it.
        prev = self.app.previous_state(self)
        if prev is not None:
            prev.draw(surface)
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 80))
        surface.blit(dim, (0, 0))
        if 0 <= self.idx < len(self.lines):
            ui.draw_dialogue_box(surface, self.speaker, self.lines[self.idx])
