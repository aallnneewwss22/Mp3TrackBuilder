from mp3trackbuilder import __version__
from mp3trackbuilder.config import APP_CONFIG
from mp3trackbuilder.core.configuration import ApplicationConfig


def test_mp3trackbuilder_configuration_contains_application_identity():
    assert APP_CONFIG.name == "Mp3TrackBuilder"
    assert APP_CONFIG.application_id == "com.aallnneewwss22.mp3trackbuilder"
    assert APP_CONFIG.version == __version__
    assert APP_CONFIG.window_title == "Mp3TrackBuilder"
    assert APP_CONFIG.publisher == "aallnneewwss22"
    assert APP_CONFIG.executable_name == "Mp3TrackBuilder.exe"
    assert APP_CONFIG.installer_filename == "Mp3TrackBuilder-installer.exe"


def test_application_configuration_supports_independent_defaults():
    config = ApplicationConfig(
        name="Example",
        application_id="com.example.app",
        version="1.2.3",
        window_title="Example Window",
        publisher="Example Publisher",
        executable_name="Example.exe",
        installer_filename="Example-setup.exe",
        default_settings={"theme": "dark"},
    )

    assert config.name == "Example"
    assert config.default_settings["theme"] == "dark"
