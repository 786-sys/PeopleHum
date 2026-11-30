from __future__ import annotations

import copy
import re
from typing import Any

from .models import GameState


class RuleEngine:
    """Deterministic game rules. This module never calls an LLM."""

    INVENTORY_LIMIT = 5

    def __init__(self, world: dict[str, Any]):
        self.world = world

    def new_state(self) -> GameState:
        start = self.world["start"]
        room_items = {
            room_id: list(room.get("items", []))
            for room_id, room in self.world["rooms"].items()
        }
        shop = self.world.get("shopkeeper") or {}
        state = GameState(
            room=start["room"],
            inventory=list(start.get("inventory", [])),
            health=int(start.get("health", 10)),
            coins=int(start.get("coins", 0)),
            flags=dict(start.get("flags", {})),
            status="playing",
            room_items=room_items,
            shop_stock={k: 1 for k in shop.get("stock", {})},
            shop_prices={k: int(v) for k, v in shop.get("stock", {}).items()},
            unlocked_exits=[],
        )
        # A world that starts at zero health is already lost; also honour a
        # win condition intentionally satisfied by the configured start state.
        self._update_terminal_status(state)
        self.assert_invariants(state)
        return state

    def execute(self, original: GameState, actions: list[dict[str, Any]]) -> tuple[GameState, list[dict[str, Any]]]:
        """Apply actions in order; keep earlier successes and stop at first failure."""
        state = copy.deepcopy(original)
        results: list[dict[str, Any]] = []
        if state.status != "playing":
            return state, results

        for action in actions:
            kind = action.get("type")
            args = action.get("args") or {}
            ok, reason = self._apply(state, kind, args)
            results.append({"type": kind, "args": args, "valid": ok, "reason": None if ok else reason})
            if not ok:
                break
            self._update_terminal_status(state)
            if state.status != "playing":
                break

        self.assert_invariants(state)
        return state, results

    def _apply(self, state: GameState, kind: str, args: dict[str, Any]) -> tuple[bool, str | None]:
        handlers = {
            "move": self._move,
            "take": self._take,
            "drop": self._drop,
            "use": self._use,
            "talk": self._talk,
            "trade": self._trade,
            "look": self._look,
            "inventory": self._inventory,
        }
        handler = handlers.get(kind)
        if handler is None:
            return False, "unknown_action"
        return handler(state, args)

    def _room(self, state: GameState) -> dict[str, Any]:
        return self.world["rooms"][state.room]

    @staticmethod
    def _norm(value: Any) -> str:
        return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")

    def _resolve_room(self, value: str) -> str | None:
        if value in self.world["rooms"]:
            return value
        target = self._norm(value)
        for room_id, room in self.world["rooms"].items():
            if target in {self._norm(room_id), self._norm(room.get("name", ""))}:
                return room_id
        return None

    def _resolve_item(self, value: str) -> str | None:
        if value in self.world["items"]:
            return value
        target = self._norm(value)
        for item_id, item in self.world["items"].items():
            if target in {self._norm(item_id), self._norm(item.get("name", ""))}:
                return item_id
        return None

    def _move(self, state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        target = args.get("direction") or args.get("room")
        if not isinstance(target, str) or not target.strip():
            return False, "missing_direction"
        exits = self._room(state).get("exits", {})
        dest = None
        direction = None
        # First resolve a known exit direction, then a destination room name/ID.
        for d, room_id in exits.items():
            if self._norm(d) == self._norm(target):
                direction, dest = d, room_id
                break
        if dest is None:
            requested_room = self._resolve_room(target)
            if requested_room:
                for d, room_id in exits.items():
                    if room_id == requested_room:
                        direction, dest = d, room_id
                        break
        if dest is None:
            return False, "no_exit"
        lock = (self._room(state).get("locked") or {}).get(direction)
        lock_key = f"{state.room}:{direction}"
        if lock and lock_key not in state.unlocked_exits:
            if lock not in state.inventory:
                return False, "locked_door"
            return False, "key_must_be_used"
        state.room = dest
        room = self._room(state)
        delta = int(room.get("health_delta", room.get("health_change", 0)) or 0)
        state.health = max(0, min(10, state.health + delta))
        return True, None

    def _take(self, state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        raw = args.get("item")
        item = self._resolve_item(raw) if isinstance(raw, str) else None
        if not item:
            return False, "unknown_item"
        if item not in state.room_items.get(state.room, []):
            return False, "item_not_here"
        if not self.world["items"].get(item, {}).get("portable", False):
            return False, "not_portable"
        if len(state.inventory) >= self.INVENTORY_LIMIT:
            return False, "inventory_full"
        state.room_items[state.room].remove(item)
        state.inventory.append(item)
        return True, None

    def _drop(self, state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        raw = args.get("item")
        item = self._resolve_item(raw) if isinstance(raw, str) else None
        if not item or item not in state.inventory:
            return False, "item_not_in_inventory"
        state.inventory.remove(item)
        state.room_items.setdefault(state.room, []).append(item)
        return True, None

    def _use(self, state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        raw = args.get("item")
        item = self._resolve_item(raw) if isinstance(raw, str) else None
        if not item or item not in state.inventory:
            return False, "item_not_in_inventory"

        room = self._room(state)
        target = str(args.get("target") or "").strip()
        locked = room.get("locked") or {}
        matching = [
            direction for direction, required_key in locked.items()
            if required_key == item and f"{state.room}:{direction}" not in state.unlocked_exits
        ]
        if item in locked.values():
            direction = None
            if target:
                normalized_target = self._norm(target)
                direction = next(
                    (
                        candidate for candidate in matching
                        if normalized_target == self._norm(candidate)
                        or f"_{self._norm(candidate)}_" in f"_{normalized_target}_"
                    ),
                    None,
                )
                # A generic "door/lock/hatch" target is safe only when one
                # unopened exit uses this key.
                if direction is None and self._norm(target) in {"door", "lock", "hatch"} and len(matching) == 1:
                    direction = matching[0]
            elif len(matching) == 1:
                direction = matching[0]
            elif len(matching) > 1:
                return False, "ambiguous_locked_exit"
            if not direction:
                return False, "no_matching_locked_exit"
            state.unlocked_exits.append(f"{state.room}:{direction}")
            return True, None

        # Optional declarative effects allow the provided world file to define
        # item behaviour without allowing the model to mutate state.
        item_data = self.world["items"].get(item, {})
        effects = item_data.get("effects") or item_data.get("use_effects") or {}
        if not effects:
            return False, "item_not_usable_here"
        required_room = effects.get("required_room")
        if required_room and state.room != required_room:
            return False, "item_wrong_location"
        if "health_delta" in effects:
            state.health = max(0, min(10, state.health + int(effects["health_delta"])))
        if "set_flag" in effects:
            flag = effects["set_flag"]
            if isinstance(flag, str):
                state.flags[flag] = True
            elif isinstance(flag, dict):
                state.flags[str(flag["name"])] = flag.get("value", True)
        if "consume" in effects and effects["consume"]:
            state.inventory.remove(item)
        return True, None

    def _talk(self, state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        shop = self.world.get("shopkeeper") or {}
        npc = args.get("npc")
        message = args.get("message")
        if not isinstance(message, str) or not message.strip():
            return False, "missing_message"
        if not shop or npc not in {shop.get("id"), "shopkeeper"}:
            return False, "unknown_npc"
        if shop.get("room") != state.room:
            return False, "npc_not_here"
        return True, None

    def _trade(self, state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        shop = self.world.get("shopkeeper") or {}
        if not shop or shop.get("room") != state.room:
            return False, "shopkeeper_not_here"
        if args.get("npc") not in {shop.get("id"), "shopkeeper"}:
            return False, "unknown_npc"
        item_raw = args.get("item")
        item = self._resolve_item(item_raw) if isinstance(item_raw, str) else None
        if not item:
            return False, "unknown_item"
        mode = args.get("mode")
        if mode == "buy":
            if state.shop_stock.get(item, 0) <= 0:
                return False, "out_of_stock"
            price = int(state.shop_prices.get(item, shop.get("stock", {}).get(item, 0)))
            if state.coins < price:
                return False, "not_enough_coins"
            if len(state.inventory) >= self.INVENTORY_LIMIT:
                return False, "inventory_full"
            if not self.world["items"].get(item, {}).get("portable", False):
                return False, "not_portable"
            state.coins -= price
            state.inventory.append(item)
            state.shop_stock[item] -= 1
            return True, None
        if mode == "sell":
            if item not in state.inventory:
                return False, "item_not_in_inventory"
            # Buyback is based on the item's configured value, not the
            # shop's (possibly discounted) retail price for that stock item.
            base_price = int(self.world["items"].get(item, {}).get("price", 0))
            buys_at = str(shop.get("buys_at", "half price, rounded down")).lower()
            sell_price = base_price // 2 if "half" in buys_at else base_price
            state.inventory.remove(item)
            state.shop_stock[item] = state.shop_stock.get(item, 0) + 1
            # Preserve a configured retail price for an item already in the
            # shop's catalogue. For newly acquired stock, use the item's value.
            state.shop_prices.setdefault(item, base_price)
            state.coins += sell_price
            return True, None
        return False, "invalid_trade_mode"

    def _look(self, state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        target = args.get("target")
        if not target:
            return True, None
        target_norm = self._norm(target)
        room_items = state.room_items.get(state.room, [])
        available_items = list(room_items) + list(state.inventory)
        if (self.world.get("shopkeeper") or {}).get("room") == state.room:
            available_items.extend(item for item, quantity in state.shop_stock.items() if quantity > 0)
        for item in available_items:
            meta = self.world["items"].get(item, {})
            if target_norm in {self._norm(item), self._norm(meta.get("name", ""))}:
                return True, None
        room = self._room(state)
        if target_norm in {"door", "lock", "hatch", "passage", "exit"} and room.get("exits"):
            return True, None
        if any(
            target_norm == self._norm(direction)
            or f"_{self._norm(direction)}_" in f"_{target_norm}_"
            for direction in room.get("exits", {})
        ):
            return True, None
        if target_norm in {self._norm(state.room), self._norm(room.get("name", "")), "around", "room"}:
            return True, None
        description = str(room.get("description", "")).lower()
        if target_norm.replace("_", " ") in description:
            return True, None
        return False, "target_not_found"

    @staticmethod
    def _inventory(state: GameState, args: dict[str, Any]) -> tuple[bool, str | None]:
        return True, None

    def _update_terminal_status(self, state: GameState) -> None:
        if state.health <= 0:
            state.health = 0
            state.status = "lost"
            return
        win = self.world.get("win", {})
        if state.room != win.get("room"):
            return
        requirements = win.get("requires", {}) or {}
        satisfied = True
        for key, expected in requirements.items():
            if key == "flag":
                satisfied = satisfied and bool(state.flags.get(str(expected), False))
            elif key == "flags" and isinstance(expected, dict):
                satisfied = satisfied and all(state.flags.get(k) == v for k, v in expected.items())
            elif key == "item":
                satisfied = satisfied and str(expected) in state.inventory
            elif key == "items" and isinstance(expected, list):
                satisfied = satisfied and all(str(x) in state.inventory for x in expected)
            else:
                satisfied = satisfied and state.flags.get(str(key)) == expected
        if satisfied:
            state.status = "won"

    def assert_invariants(self, state: GameState) -> None:
        if state.room not in self.world["rooms"]:
            raise AssertionError("State references an unknown room")
        if set(state.room_items) != set(self.world["rooms"]):
            raise AssertionError("Room item locations do not match the world rooms")
        if not isinstance(state.flags, dict):
            raise AssertionError("Flags must be a mapping")
        if not 0 <= state.health <= 10:
            raise AssertionError("Health must remain between 0 and 10")
        if state.coins < 0:
            raise AssertionError("Coins cannot be negative")
        if len(state.inventory) > self.INVENTORY_LIMIT:
            raise AssertionError("Inventory limit exceeded")
        locations: list[str] = list(state.inventory)
        for items in state.room_items.values():
            locations.extend(items)
        for item, quantity in state.shop_stock.items():
            if quantity < 0:
                raise AssertionError("Shop stock cannot be negative")
            locations.extend([item] * quantity)
        if any(item not in self.world["items"] for item in locations):
            raise AssertionError("Unknown item found in an item location")
        if any(item not in self.world["items"] for item in state.shop_prices):
            raise AssertionError("Shop price references an unknown item")
        valid_locked_exits = {
            f"{room_id}:{direction}"
            for room_id, room in self.world["rooms"].items()
            for direction in (room.get("locked") or {})
        }
        if any(exit_id not in valid_locked_exits for exit_id in state.unlocked_exits):
            raise AssertionError("State contains an unknown unlocked exit")
        # Compare counts with the initial world configuration. The only allowed
        # exception is an item explicitly consumed by a declarative use effect.
        expected: dict[str, int] = {}
        for values in self.world["rooms"].values():
            for item in values.get("items", []):
                expected[item] = expected.get(item, 0) + 1
        for item in self.world.get("start", {}).get("inventory", []):
            expected[item] = expected.get(item, 0) + 1
        for item in (self.world.get("shopkeeper") or {}).get("stock", {}):
            # The assigned world format uses item -> price, not item -> quantity.
            # The engine initializes one available copy of each listed stock item.
            expected[item] = expected.get(item, 0) + 1
        actual: dict[str, int] = {}
        for item in locations:
            actual[item] = actual.get(item, 0) + 1
        for item in set(expected) | set(actual):
            initial_count = expected.get(item, 0)
            actual_count = actual.get(item, 0)
            item_meta = self.world["items"].get(item, {})
            if item_meta.get("consumable"):
                if actual_count > initial_count:
                    raise AssertionError(f"Item conservation violated for {item}")
            elif actual_count != initial_count:
                raise AssertionError(f"Item conservation violated for {item}: expected {initial_count}, got {actual_count}")
        if state.status not in {"playing", "won", "lost"}:
            raise AssertionError("Invalid game status")
        if state.health == 0 and state.status != "lost":
            raise AssertionError("A player at zero health must have lost")
        if state.status == "lost" and state.health != 0:
            raise AssertionError("A lost game must have zero health")
