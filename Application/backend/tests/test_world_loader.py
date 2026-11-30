import copy

import pytest
import yaml

from app.game.world_loader import WorldLoadError, load_world


def test_world_loader_accepts_authored_world(world, tmp_path):
    path = tmp_path / "world.yaml"
    path.write_text(yaml.safe_dump(world), encoding="utf-8")
    loaded = load_world(path)
    assert loaded["start"]["room"] == "tide_gate"


def test_world_loader_rejects_duplicate_item_placement(world, tmp_path):
    broken = copy.deepcopy(world)
    broken["rooms"]["map_gallery"]["items"].append("rope")
    path = tmp_path / "world.yaml"
    path.write_text(yaml.safe_dump(broken), encoding="utf-8")
    with pytest.raises(WorldLoadError, match="placed more than once"):
        load_world(path)


def test_world_loader_rejects_unplaced_items(world, tmp_path):
    broken = copy.deepcopy(world)
    broken["rooms"]["tide_gate"]["items"].remove("rope")
    path = tmp_path / "world.yaml"
    path.write_text(yaml.safe_dump(broken), encoding="utf-8")
    with pytest.raises(WorldLoadError, match="not placed exactly once"):
        load_world(path)
