"""Mp3TrackBuilder-specific application identity and defaults."""

from mp3trackbuilder import __version__
from mp3trackbuilder.core.configuration import ApplicationConfig

APP_CONFIG = ApplicationConfig(
    name="Mp3TrackBuilder",
    application_id="com.aallnneewwss22.mp3trackbuilder",
    version=__version__,
    window_title="Mp3TrackBuilder",
    publisher="aallnneewwss22",
    executable_name="Mp3TrackBuilder.exe",
    installer_filename="Mp3TrackBuilder-installer.exe",
)
