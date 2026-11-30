from pathlib import Path

from app.config import ROOT_DIR, _project_path


def test_relative_environment_paths_resolve_from_project_root():
    assert _project_path("game/world.yaml", ROOT_DIR / "missing.yaml") == (ROOT_DIR / "game" / "world.yaml").resolve()
    assert _project_path("data/game.db", ROOT_DIR / "missing.db") == (ROOT_DIR / "data" / "game.db").resolve()


def test_absolute_environment_path_is_preserved(tmp_path):
    absolute = tmp_path / "custom-world.yaml"
    assert _project_path(str(absolute), ROOT_DIR / "missing.yaml") == absolute.resolve()
