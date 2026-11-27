"""Safety checks for the production settings module."""
import importlib
import sys

import pytest
from django.core.exceptions import ImproperlyConfigured


def _reload_settings():
    sys.modules.pop("config.settings", None)
    return importlib.import_module("config.settings")


def test_missing_secret_key_in_production_raises(monkeypatch):
    monkeypatch.delenv("DJANGO_SECRET_KEY", raising=False)
    monkeypatch.setenv("DJANGO_DEBUG", "False")
    with pytest.raises(ImproperlyConfigured):
        _reload_settings()
    _restore()


def test_secret_key_taken_from_environment(monkeypatch):
    monkeypatch.setenv("DJANGO_SECRET_KEY", "abc123")
    monkeypatch.setenv("DJANGO_DEBUG", "False")
    mod = _reload_settings()
    assert mod.SECRET_KEY == "abc123" and mod.DEBUG is False
    assert mod.SESSION_COOKIE_SECURE is True
    _restore()


def _restore():
    sys.modules.pop("config.settings", None)
