import importlib

import app.config as config


def test_profile_adds_second_env_file(monkeypatch):
    monkeypatch.setenv("DOCPILOT_PROFILE", "local")
    importlib.reload(config)
    assert config.ENV_FILES == (".env", ".env.local")
    monkeypatch.delenv("DOCPILOT_PROFILE")
    importlib.reload(config)
    assert config.ENV_FILES == (".env",)
