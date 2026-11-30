from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import yaml


class WorldLoadError(ValueError):
    pass


def load_world(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise WorldLoadError(
            f"World file not found: {path}. Ensure game/world.yaml is present or set WORLD_PATH to a valid file."
        )
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise WorldLoadError(f"Could not read world file: {exc}") from exc
    if not isinstance(data, dict):
        raise WorldLoadError("world.yaml must contain a YAML object")
    for key in ("start", "rooms", "items", "win"):
        if key not in data:
            raise WorldLoadError(f"world.yaml is missing required top-level key: {key}")
    if not isinstance(data["rooms"], dict) or not data["rooms"]:
        raise WorldLoadError("world.yaml must define at least one room")
    if not isinstance(data["items"], dict):
        raise WorldLoadError("world.yaml items must be a mapping")
    if not isinstance(data["start"], dict):
        raise WorldLoadError("world.yaml start must be an object")
    if not isinstance(data["start"].get("inventory", []), list):
        raise WorldLoadError("start.inventory must be a list")
    if not isinstance(data["start"].get("flags", {}), dict):
        raise WorldLoadError("start.flags must be a mapping")
    start_room = data.get("start", {}).get("room")
    if start_room not in data["rooms"]:
        raise WorldLoadError(f"Starting room '{start_room}' is not defined in rooms")
    for room_id, room in data["rooms"].items():
        if not isinstance(room, dict):
            raise WorldLoadError(f"Room '{room_id}' must be an object")
        if not isinstance(room.get("exits", {}), dict):
            raise WorldLoadError(f"Room '{room_id}' exits must be a mapping")
        if not isinstance(room.get("items", []), list):
            raise WorldLoadError(f"Room '{room_id}' items must be a list")
        if not isinstance(room.get("locked", {}), dict):
            raise WorldLoadError(f"Room '{room_id}' locked exits must be a mapping")
        for direction, destination in room.get("exits", {}).items():
            if destination not in data["rooms"]:
                raise WorldLoadError(
                    f"Room '{room_id}' exit '{direction}' points to unknown room '{destination}'"
                )
        for item_id in room.get("items", []):
            if item_id not in data["items"]:
                raise WorldLoadError(f"Room '{room_id}' contains unknown item '{item_id}'")
        for direction, key_id in (room.get("locked") or {}).items():
            if direction not in room.get("exits", {}):
                raise WorldLoadError(f"Room '{room_id}' locks '{direction}' but has no such exit")
            if key_id not in data["items"]:
                raise WorldLoadError(f"Room '{room_id}' locked exit '{direction}' uses unknown key '{key_id}'")
            key_data = data["items"].get(key_id)
            if not isinstance(key_data, dict) or not key_data.get("portable", False):
                raise WorldLoadError(f"Key '{key_id}' for locked exit '{room_id}:{direction}' must be portable")
    for item_id in data["start"].get("inventory", []):
        if item_id not in data["items"]:
            raise WorldLoadError(f"Starting inventory contains unknown item '{item_id}'")
    shop = data.get("shopkeeper") or {}
    if not isinstance(shop, dict):
        raise WorldLoadError("shopkeeper must be an object")
    if shop and shop.get("room") not in data["rooms"]:
        raise WorldLoadError("shopkeeper.room must reference a known room")
    if not isinstance(shop.get("stock", {}), dict):
        raise WorldLoadError("shopkeeper.stock must map item IDs to prices")
    for item_id, price in shop.get("stock", {}).items():
        if item_id not in data["items"]:
            raise WorldLoadError(f"Shop stock contains unknown item '{item_id}'")
        try:
            if int(price) < 0:
                raise ValueError
        except (TypeError, ValueError) as exc:
            raise WorldLoadError(f"Shop price for '{item_id}' must be a non-negative integer") from exc
    for item_id, item in data["items"].items():
        if not isinstance(item, dict):
            raise WorldLoadError(f"Item '{item_id}' must be an object")
        if "price" in item:
            try:
                if int(item["price"]) < 0:
                    raise ValueError
            except (TypeError, ValueError) as exc:
                raise WorldLoadError(f"Item price for '{item_id}' must be a non-negative integer") from exc
        effects = item.get("effects") or item.get("use_effects") or {}
        if effects and not isinstance(effects, dict):
            raise WorldLoadError(f"Effects for '{item_id}' must be a mapping")
        required_room = effects.get("required_room") if isinstance(effects, dict) else None
        if required_room and required_room not in data["rooms"]:
            raise WorldLoadError(f"Item '{item_id}' requires unknown room '{required_room}'")
        if effects.get("consume") and not item.get("consumable", False):
            raise WorldLoadError(f"Item '{item_id}' declares consume=true but is not marked consumable")
        if "health_delta" in effects:
            try:
                int(effects["health_delta"])
            except (TypeError, ValueError) as exc:
                raise WorldLoadError(f"Item '{item_id}' health_delta must be an integer") from exc
    if not isinstance(data.get("win"), dict):
        raise WorldLoadError("win must be an object")
    win_room = data.get("win", {}).get("room")
    if win_room not in data["rooms"]:
        raise WorldLoadError(f"Win room '{win_room}' is not defined in rooms")
    win_requires = data["win"].get("requires", {}) or {}
    if not isinstance(win_requires, dict):
        raise WorldLoadError("win.requires must be a mapping")
    for field in ("item",):
        required_item = win_requires.get(field)
        if required_item is not None and required_item not in data["items"]:
            raise WorldLoadError(f"win.requires.{field} references unknown item '{required_item}'")
    required_items = win_requires.get("items", [])
    if not isinstance(required_items, list):
        raise WorldLoadError("win.requires.items must be a list")
    for required_item in required_items:
        if required_item not in data["items"]:
            raise WorldLoadError(f"win.requires.items references unknown item '{required_item}'")
    try:
        start_health = int(data["start"].get("health", 10))
        start_coins = int(data["start"].get("coins", 0))
    except (TypeError, ValueError) as exc:
        raise WorldLoadError("Starting health and coins must be integers") from exc
    if not 0 <= start_health <= 10:
        raise WorldLoadError("Starting health must be between 0 and 10")
    if start_coins < 0:
        raise WorldLoadError("Starting coins cannot be negative")
    if len(data["start"].get("inventory", [])) > 5:
        raise WorldLoadError("Starting inventory cannot exceed five items")

    # The brief's conservation rule requires every declared item to start in
    # exactly one place: a room, the player's inventory, or shop stock.
    initial_locations = Counter()
    for room in data["rooms"].values():
        initial_locations.update(room.get("items", []))
    initial_locations.update(data["start"].get("inventory", []))
    initial_locations.update(shop.get("stock", {}).keys())
    undeployed = sorted(set(data["items"]) - set(initial_locations))
    duplicated = sorted(item_id for item_id, count in initial_locations.items() if count != 1)
    if undeployed:
        raise WorldLoadError("Items not placed exactly once: " + ", ".join(undeployed))
    if duplicated:
        raise WorldLoadError("Items placed more than once: " + ", ".join(duplicated))
    return data
