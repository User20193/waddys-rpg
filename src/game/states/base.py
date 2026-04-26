"""Base class for all game states."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pygame


class State(ABC):
    """A screen / mode in the game (menu, overworld, combat, ...).

    The :class:`App` runs whatever state is on top of its stack. States can push
    new states (e.g. opening a dialogue) and pop themselves when done.
    """

    def __init__(self, app) -> None:
        self.app = app
        self.done: bool = False  # set to True to pop this state

    def enter(self) -> None:  # noqa: B027 - intentionally no-op
        """Called when this state becomes the active state."""

    def exit(self) -> None:  # noqa: B027 - intentionally no-op
        """Called when this state is popped or replaced."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None: ...

    @abstractmethod
    def update(self, dt: float) -> None: ...

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None: ...
