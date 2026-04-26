"""Main application: pygame init, the state stack and the game loop."""

from __future__ import annotations

import pygame

from game import config as C


class App:
    """Top-level game runner.

    Owns the pygame display and a stack of :class:`State` objects. The state on
    the top of the stack receives input and updates each frame; states under it
    are still drawn (e.g. the overworld behind a dialogue) but not updated.
    """

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(C.TITLE)
        self.screen = pygame.display.set_mode((C.SCREEN_W, C.SCREEN_H))
        self.clock = pygame.time.Clock()
        self._states: list = []
        self._running = False

        # Lazy import so importing ``game.app`` doesn't drag the whole tree.
        from game.states.menu import MenuState

        self.push(MenuState(self))

    # --- state stack management --------------------------------------------

    def push(self, state) -> None:
        self._states.append(state)
        state.enter()

    def replace(self, state) -> None:
        if self._states:
            top = self._states.pop()
            top.exit()
        self.push(state)

    def pop(self) -> None:
        if not self._states:
            return
        top = self._states.pop()
        top.exit()
        if self._states:
            new_top = self._states[-1]
            on_resume = getattr(new_top, "on_resume", None)
            if callable(on_resume):
                on_resume()

    def previous_state(self, ref) -> object | None:
        try:
            i = self._states.index(ref)
        except ValueError:
            return None
        if i == 0:
            return None
        return self._states[i - 1]

    def quit(self) -> None:
        self._running = False

    # --- main loop ----------------------------------------------------------

    def run(self) -> None:
        self._running = True
        try:
            while self._running and self._states:
                dt = self.clock.tick(C.FPS) / 1000.0
                top = self._states[-1]

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self._running = False
                        break
                    top.handle_event(event)

                if not self._running:
                    break

                top.update(dt)

                # Draw only the top state. Modal states (e.g. dialogue) ask for
                # the previous state via :meth:`previous_state` and draw it
                # themselves first, so they can layer on top.
                self._states[-1].draw(self.screen)

                pygame.display.flip()

                if top.done:
                    self.pop()
        finally:
            pygame.quit()
