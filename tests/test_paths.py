import pytest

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
