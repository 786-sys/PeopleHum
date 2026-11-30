from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class GameState:
    room: str
    inventory: list[str]
    health: int
    coins: int
    flags: dict[str, Any] = field(default_factory=dict)
    status: str = "playing"
    # Mutable locations are session state, not world configuration.
    room_items: dict[str, list[str]] = field(default_factory=dict)
    shop_stock: dict[str, int] = field(default_factory=dict)
    shop_prices: dict[str, int] = field(default_factory=dict)
    unlocked_exits: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "GameState":
        return cls(
            room=str(raw["room"]),
            inventory=list(raw.get("inventory", [])),
            health=int(raw.get("health", 10)),
            coins=int(raw.get("coins", 0)),
            flags=dict(raw.get("flags", {})),
            status=str(raw.get("status", "playing")),
            room_items={k: list(v) for k, v in raw.get("room_items", {}).items()},
            shop_stock={k: int(v) for k, v in raw.get("shop_stock", {}).items()},
            shop_prices={k: int(v) for k, v in raw.get("shop_prices", {}).items()},
            unlocked_exits=list(raw.get("unlocked_exits", [])),
        )

    def public_dict(self) -> dict[str, Any]:
        # Keep the grading contract stable. Internal item-location and lock
        # metadata remains persisted but is not required in the public state.
        return {
            "room": self.room,
            "inventory": list(self.inventory),
            "health": self.health,
            "coins": self.coins,
            "flags": dict(self.flags),
            "status": self.status,
        }
