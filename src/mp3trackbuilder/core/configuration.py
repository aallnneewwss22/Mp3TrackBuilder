"""Application configuration shared by the technical foundation."""

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ApplicationConfig:
    """Identity and default settings supplied by an individual application."""

    name: str
    application_id: str
    version: str
    window_title: str
    publisher: str
    executable_name: str
    installer_filename: str
    icon_path: str | None = None
    default_settings: Mapping[str, object] = field(default_factory=dict)
