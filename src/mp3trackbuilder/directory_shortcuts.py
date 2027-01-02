"""Create portable shortcuts inside configured directories."""

import base64
import logging
import os
import subprocess
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def ensure_directory_shortcut(directory: Path) -> bool:
    """Create a non-overwriting shortcut to a directory inside itself.

    Windows uses a native .lnk shell shortcut. Other platforms use a relative
    symbolic link named <directory>.lnk pointing to the current directory.
    Return True when created and False when one already exists or the directory
    is not available.
    """
    directory = Path(directory).expanduser().resolve()
    if not directory.is_dir():
        return False

    shortcut_path = directory / f"{directory.name}.lnk"
    if os.path.lexists(shortcut_path):
        return False

    try:
        if sys.platform == "win32":
            _create_windows_shortcut(shortcut_path, directory)
        else:
            shortcut_path.symlink_to(".")
    except FileExistsError:
        return False
    except (OSError, subprocess.SubprocessError) as error:
        logger.warning("Unable to create shortcut %s: %s", shortcut_path, error)
        return False

    return True


def _create_windows_shortcut(shortcut_path: Path, target_path: Path) -> None:
    """Create a Windows Shell Link using the built-in Windows Script Host."""
    encoded_shortcut = base64.b64encode(
        str(shortcut_path).encode("utf-8")
    ).decode("ascii")
    encoded_target = base64.b64encode(str(target_path).encode("utf-8")).decode(
        "ascii"
    )
    script = (
        "$shortcutPath = [Text.Encoding]::UTF8.GetString("
        f"[Convert]::FromBase64String('{encoded_shortcut}')); "
        "$targetPath = [Text.Encoding]::UTF8.GetString("
        f"[Convert]::FromBase64String('{encoded_target}')); "
        "$shell = New-Object -ComObject WScript.Shell; "
        "$shortcut = $shell.CreateShortcut($shortcutPath); "
        "$shortcut.TargetPath = $targetPath; "
        "$shortcut.Save()"
    )
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startupinfo.wShowWindow = subprocess.SW_HIDE
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        check=True,
        capture_output=True,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
        startupinfo=startupinfo,
    )


def is_directory_shortcut(path: Path) -> bool:
    """Return whether a child path is this directory's own shortcut."""
    path = Path(path)
    if path.name != f"{path.parent.name}.lnk":
        return False
    if sys.platform == "win32":
        return path.is_file()
    try:
        return path.is_symlink() and path.readlink() == Path(".")
    except OSError:
        return False
