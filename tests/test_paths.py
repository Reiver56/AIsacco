import pytest

from env.log_reader import parse_line
from env.paths import find_log


def test_find_log_uses_the_environment_variable(monkeypatch, tmp_path):
    fake = tmp_path / "log.txt"
    monkeypatch.setenv("ISAAC_LOG", str(fake))
    assert find_log() == fake


def test_find_log_fails_when_nothing_is_found(monkeypatch, tmp_path):
    monkeypatch.delenv("ISAAC_LOG", raising=False)
    monkeypatch.setattr("env.paths.candidate_paths", lambda: [tmp_path / "nope.txt"])
    with pytest.raises(FileNotFoundError):
        find_log()


def test_parse_line_returns_the_state():
    line = '[INFO] - Lua Debug: [BOT] {"frame": 3, "player": {"x": 320, "y": 380}}'
    assert parse_line(line) == {"frame": 3, "player": {"x": 320, "y": 380}}


def test_parse_line_ignores_other_lines():
    assert parse_line("[INFO] - Lua Debug: something else") is None
