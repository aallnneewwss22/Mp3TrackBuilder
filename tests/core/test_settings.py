from PySide6.QtCore import QSettings

from mp3trackbuilder.core.configuration import ApplicationConfig
from mp3trackbuilder.core.settings import SettingsStore


def make_config(default_settings=None):
    return ApplicationConfig(
        name="Example",
        application_id="com.example.app",
        version="1.0.0",
        window_title="Example",
        publisher="Example Publisher",
        executable_name="Example.exe",
        installer_filename="Example-setup.exe",
        default_settings=default_settings or {},
    )


def make_backend(tmp_path):
    return QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)


def test_settings_store_returns_configured_default_when_key_is_missing(tmp_path):
    store = SettingsStore(
        make_config({"window/width": 900}),
        backend=make_backend(tmp_path),
    )

    assert store.value("window/width") == 900
    assert store.value("missing/key") is None


def test_settings_store_prefers_explicit_default_over_configured_default(tmp_path):
    store = SettingsStore(
        make_config({"window/width": 900}),
        backend=make_backend(tmp_path),
    )

    assert store.value("window/width", 640) == 640
    assert store.value("missing/key", "fallback") == "fallback"


def test_settings_store_writes_and_reads_values(tmp_path):
    backend = make_backend(tmp_path)
    store = SettingsStore(make_config(), backend=backend)

    store.set_value("directories/input_count", 3)
    store.set_value("directories/input_1", "/music")
    store.sync()

    assert store.value("directories/input_count") == 3
    assert store.value("directories/input_1") == "/music"


def test_settings_store_removes_stored_value_and_restores_default(tmp_path):
    store = SettingsStore(
        make_config({"directories/input_count": 1}),
        backend=make_backend(tmp_path),
    )

    store.set_value("directories/input_count", 4)
    assert store.contains("directories/input_count")

    store.remove("directories/input_count")

    assert not store.contains("directories/input_count")
    assert store.value("directories/input_count") == 1


def test_settings_store_uses_independent_backend_per_application(tmp_path):
    first_backend = QSettings(
        str(tmp_path / "first.ini"), QSettings.Format.IniFormat
    )
    second_backend = QSettings(
        str(tmp_path / "second.ini"), QSettings.Format.IniFormat
    )
    first_store = SettingsStore(make_config(), backend=first_backend)
    second_store = SettingsStore(
        make_config({"shared/key": "second default"}),
        backend=second_backend,
    )

    first_store.set_value("shared/key", "first application")

    assert first_store.value("shared/key") == "first application"
    assert second_store.value("shared/key") == "second default"


def test_settings_store_creates_qsettings_from_application_identity(monkeypatch):
    from mp3trackbuilder.core import settings as settings_module

    created = {}

    class FakeBackend:
        def contains(self, key):
            return False

        def value(self, key):
            return None

    def fake_qsettings(organization, application):
        created["organization"] = organization
        created["application"] = application
        return FakeBackend()

    monkeypatch.setattr(settings_module, "QSettings", fake_qsettings)

    SettingsStore(make_config())

    assert created == {
        "organization": "Example Publisher",
        "application": "Example",
    }
