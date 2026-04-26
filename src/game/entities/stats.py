"""Character stats with level-up logic, used by both player and enemies."""

from __future__ import annotations

from dataclasses import dataclass

from game import config as C


@dataclass
class Stats:
    level: int = 1
    xp: int = 0
    max_hp: int = C.BASE_HP
    hp: int = C.BASE_HP
    max_mp: int = C.BASE_MP
    mp: int = C.BASE_MP
    atk: int = C.BASE_ATK
    df: int = C.BASE_DEF

    def xp_to_next(self) -> int:
        return self.level * C.XP_PER_LEVEL

    def gain_xp(self, amount: int) -> int:
        """Add XP, returns the number of levels gained."""
        self.xp += amount
        levels = 0
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            self.level += 1
            self.max_hp += 6
            self.max_mp += 2
            self.atk += 2
            self.df += 1
            self.hp = self.max_hp
            self.mp = self.max_mp
            levels += 1
        return levels

    def take_damage(self, amount: int, *, defending: bool = False) -> int:
        if defending:
            amount = round(amount * C.DEFEND_DAMAGE_REDUCTION)
        amount = max(1, amount)
        self.hp = max(0, self.hp - amount)
        return amount

    def heal(self, amount: int) -> None:
        self.hp = min(self.max_hp, self.hp + amount)

    def is_dead(self) -> bool:
        return self.hp <= 0

    def to_dict(self) -> dict:
        return {
            "level": self.level,
            "xp": self.xp,
            "max_hp": self.max_hp,
            "hp": self.hp,
            "max_mp": self.max_mp,
            "mp": self.mp,
            "atk": self.atk,
            "df": self.df,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Stats:
        return cls(
            level=data.get("level", 1),
            xp=data.get("xp", 0),
            max_hp=data.get("max_hp", C.BASE_HP),
            hp=data.get("hp", C.BASE_HP),
            max_mp=data.get("max_mp", C.BASE_MP),
            mp=data.get("mp", C.BASE_MP),
            atk=data.get("atk", C.BASE_ATK),
            df=data.get("df", C.BASE_DEF),
        )
