"""Turn-based combat: Attack / Defend / Flee."""

from __future__ import annotations

import random

import pygame

from game import assets, ui
from game import config as C


class CombatState:
    """A simple turn-based fight between the player and one enemy.

    Flow per turn:
      1. Player picks an action (Attack / Defend / Flee) -> log a message.
      2. After a brief pause, enemy acts (always Attack for the MVP).
      3. Check victory / defeat / fled.
    """

    ACTIONS = ("Attack", "Defend", "Flee")

    def __init__(self, app, *, player, enemy) -> None:
        self.app = app
        self.player = player
        self.enemy = enemy
        self.done = False

        self.selected = 0
        self.log: list[str] = ["A wild slime appears!"]
        self.phase = "player"  # "player" | "enemy" | "ended"
        self._timer = 0.0
        self._pending_player_action: str | None = None
        self._defending = False
        self._rng = random.Random()
        self.outcome: str | None = None  # "win" | "lose" | "flee"

    def enter(self) -> None:
        pass

    def exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.phase != "player" or event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
            self.selected = (self.selected - 1) % len(self.ACTIONS)
        elif event.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
            self.selected = (self.selected + 1) % len(self.ACTIONS)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
            self._commit_player_action()

    # --- turn flow ----------------------------------------------------------

    def _commit_player_action(self) -> None:
        action = self.ACTIONS[self.selected]
        self._pending_player_action = action
        self._defending = False
        if action == "Attack":
            dmg = max(1, self.player.stats.atk - self.enemy.stats.df + self._rng.randint(-1, 2))
            actual = self.enemy.stats.take_damage(dmg)
            self._log(f"You strike the slime for {actual} damage.")
            if self.enemy.stats.is_dead():
                self.enemy.alive = False
                self._end("win")
                return
        elif action == "Defend":
            self._defending = True
            self._log("You raise your guard.")
        elif action == "Flee":
            if self._rng.random() < 0.6:
                self._log("You slip away from the fight.")
                self._end("flee")
                return
            else:
                self._log("You try to flee — but the slime blocks your path!")

        self.phase = "enemy"
        self._timer = 0.7

    def _enemy_turn(self) -> None:
        dmg = max(1, self.enemy.stats.atk - self.player.stats.df + self._rng.randint(-1, 2))
        actual = self.player.stats.take_damage(dmg, defending=self._defending)
        verb = "grazes you" if self._defending else "lashes at you"
        self._log(f"The slime {verb} for {actual} damage.")
        if self.player.stats.is_dead():
            self._end("lose")
            return
        self.phase = "player"

    def _end(self, outcome: str) -> None:
        self.phase = "ended"
        self.outcome = outcome
        if outcome == "win":
            gained = self.enemy.xp_reward
            levels = self.player.stats.gain_xp(gained)
            self._log(f"Victory! You gain {gained} XP.")
            if levels > 0:
                self._log(f"Level up! You are now level {self.player.stats.level}.")
        elif outcome == "lose":
            self._log("You collapse... (returning to menu)")
        self._timer = 1.6  # show end log for a beat

    def _log(self, msg: str) -> None:
        self.log.append(msg)
        if len(self.log) > 5:
            self.log = self.log[-5:]

    # --- update / draw ------------------------------------------------------

    def update(self, dt: float) -> None:
        if self.phase == "enemy":
            self._timer -= dt
            if self._timer <= 0:
                self._enemy_turn()
        elif self.phase == "ended":
            self._timer -= dt
            if self._timer <= 0:
                self.done = True

    def draw(self, surface: pygame.Surface) -> None:
        # Background — a "battle stage"
        surface.fill((30, 25, 50))
        # ground
        pygame.draw.rect(surface, (60, 70, 60), pygame.Rect(0, C.SCREEN_H - 220, C.SCREEN_W, 220))

        # Enemy
        enemy_sprite = assets.slime_sprite()
        scaled = pygame.transform.scale(enemy_sprite, (C.TILE_SIZE * 3, C.TILE_SIZE * 3))
        enemy_rect = scaled.get_rect(center=(C.SCREEN_W * 3 // 4, C.SCREEN_H // 2 - 20))
        if self.enemy.alive:
            surface.blit(scaled, enemy_rect)

        # Player (back view-ish — just the regular sprite, scaled)
        player_sprite = assets.player_sprite("up")
        p_scaled = pygame.transform.scale(player_sprite, (C.TILE_SIZE * 3, C.TILE_SIZE * 3))
        player_rect = p_scaled.get_rect(center=(C.SCREEN_W // 4, C.SCREEN_H // 2 + 40))
        surface.blit(p_scaled, player_rect)

        # Player & enemy nameplates with HP
        self._draw_nameplate(
            surface, "Hero", self.player.stats, pygame.Rect(20, 20, 240, 60), color=C.GREEN
        )
        self._draw_nameplate(
            surface,
            f"Slime Lv {self.enemy.stats.level}",
            self.enemy.stats,
            pygame.Rect(C.SCREEN_W - 260, 20, 240, 60),
            color=C.RED,
        )

        # Log
        log_rect = pygame.Rect(20, C.SCREEN_H - 200, C.SCREEN_W - 40, 80)
        ui.draw_panel(surface, log_rect)
        for i, line in enumerate(self.log[-4:]):
            ui.draw_text(
                surface, line, (log_rect.x + 12, log_rect.y + 6 + i * 18), color=C.WHITE, size=16
            )

        # Action menu
        menu_rect = pygame.Rect(20, C.SCREEN_H - 110, C.SCREEN_W - 40, 90)
        ui.draw_panel(surface, menu_rect)
        if self.phase == "player":
            for i, action in enumerate(self.ACTIONS):
                color = C.YELLOW if i == self.selected else C.LIGHT_GRAY
                prefix = "> " if i == self.selected else "  "
                ui.draw_text(
                    surface,
                    f"{prefix}{action}",
                    (menu_rect.x + 30 + i * 220, menu_rect.y + 18),
                    color=color,
                    size=24,
                    bold=(i == self.selected),
                )
            ui.draw_text(
                surface,
                "←/→ select   Enter confirm",
                (menu_rect.right - 14, menu_rect.bottom - 22),
                color=C.GRAY,
                size=14,
                right=True,
            )
        elif self.phase == "enemy":
            ui.draw_text(
                surface,
                "Slime is acting...",
                (menu_rect.centerx, menu_rect.centery),
                color=C.WHITE,
                size=20,
                centered=True,
            )
        else:
            ui.draw_text(
                surface,
                "...",
                (menu_rect.centerx, menu_rect.centery),
                color=C.WHITE,
                size=20,
                centered=True,
            )

    def _draw_nameplate(
        self,
        surface: pygame.Surface,
        name: str,
        stats,
        rect: pygame.Rect,
        *,
        color: tuple[int, int, int],
    ) -> None:
        ui.draw_panel(surface, rect)
        ui.draw_text(surface, name, (rect.x + 12, rect.y + 6), color=color, size=18, bold=True)
        ui.draw_text(
            surface,
            f"Lv {stats.level}",
            (rect.right - 12, rect.y + 8),
            color=C.LIGHT_GRAY,
            size=14,
            right=True,
        )
        bar = pygame.Rect(rect.x + 12, rect.y + 32, rect.w - 24, 14)
        ui.draw_bar(surface, bar, stats.hp, stats.max_hp, color=C.RED)
        ui.draw_text(
            surface,
            f"{stats.hp}/{stats.max_hp}",
            (bar.centerx, bar.centery),
            color=C.WHITE,
            size=12,
            centered=True,
        )
