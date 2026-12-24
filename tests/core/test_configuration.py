from gptpython import __version__
from gptpython.config import APP_CONFIG
from gptpython.core.configuration import ApplicationConfig


def test_gptpython_configuration_contains_application_identity():
    assert APP_CONFIG.name == "GPTpython"
    assert APP_CONFIG.application_id == "com.aallnneewwss22.gptpython"
    assert APP_CONFIG.version == __version__
    assert APP_CONFIG.window_title == "GPTpython"
    assert APP_CONFIG.publisher == "aallnneewwss22"
    assert APP_CONFIG.executable_name == "GPTpython.exe"
    assert APP_CONFIG.installer_filename == "GPTpython-installer.exe"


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
