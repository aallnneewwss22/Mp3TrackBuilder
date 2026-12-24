"""GPTpython-specific application identity and defaults."""

from gptpython import __version__
from gptpython.core.configuration import ApplicationConfig

APP_CONFIG = ApplicationConfig(
    name="GPTpython",
    application_id="com.aallnneewwss22.gptpython",
    version=__version__,
    window_title="GPTpython",
    publisher="aallnneewwss22",
    executable_name="GPTpython.exe",
    installer_filename="GPTpython-installer.exe",
)
