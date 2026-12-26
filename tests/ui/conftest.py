"""Isolate the default QSettings backend for each UI test."""

from PySide6.QtCore import QSettings
import pytest

from mp3trackbuilder.core.settings import SettingsStore
from mp3trackbuilder.ui import main_window


@pytest.fixture(autouse=True)
def isolate_application_settings(monkeypatch, tmp_path):
    backend_path = tmp_path / "application-settings.ini"

    def create_settings_store(config):
        backend = QSettings(str(backend_path), QSettings.Format.IniFormat)
        return SettingsStore(config, backend)

    monkeypatch.setattr(main_window, "SettingsStore", create_settings_store)
