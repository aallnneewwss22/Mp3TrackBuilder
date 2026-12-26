"""Generic persistent settings service backed by Qt QSettings."""

from collections.abc import Mapping
from typing import Any

from PySide6.QtCore import QSettings

from mp3trackbuilder.core.configuration import ApplicationConfig

_UNSET = object()


class SettingsStore:
    """Read and write application settings without knowing application-specific keys.

    The application identity is taken from ApplicationConfig. Applications
    provide their own defaults through default_settings; this class only
    supplies the storage mechanism.
    """

    def __init__(
        self,
        config: ApplicationConfig,
        backend: QSettings | None = None,
    ) -> None:
        self._defaults: Mapping[str, object] = config.default_settings
        self._settings = (
            backend
            if backend is not None
            else QSettings(config.publisher, config.name)
        )

    def value(self, key: str, default: Any = _UNSET) -> Any:
        """Return a stored value, falling back to an explicit or configured default."""
        if self._settings.contains(key):
            return self._settings.value(key)

        if default is not _UNSET:
            return default

        return self._defaults.get(key)

    def set_value(self, key: str, value: object) -> None:
        """Store a value under the supplied application-specific key."""
        self._settings.setValue(key, value)

    def contains(self, key: str) -> bool:
        """Return whether a value is explicitly stored for this key."""
        return self._settings.contains(key)

    def remove(self, key: str) -> None:
        """Remove a stored value without changing the configured default."""
        self._settings.remove(key)

    def sync(self) -> None:
        """Synchronize pending changes with the underlying persistent storage."""
        self._settings.sync()
