from pathlib import Path

import pytest
import yaml

from app.game.engine import RuleEngine


@pytest.fixture

def world():
    path = Path(__file__).resolve().parents[2] / "game" / "world.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


@pytest.fixture

def engine(world):
    return RuleEngine(world)


@pytest.fixture

def state(engine):
    return engine.new_state()
