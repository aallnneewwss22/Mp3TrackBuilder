import base64
import re
import sys
from pathlib import Path

import pytest
from PySide6.QtWidgets import QLineEdit, QPushButton

from mp3trackbuilder import directory_shortcuts
from mp3trackbuilder.distribution import preview_mp3_distribution
from mp3trackbuilder.ui import main_window
from mp3trackbuilder.ui.main_window import MainWindow


@pytest.mark.skipif(sys.platform == "win32", reason="Linux symlink behavior")
def test_linux_shortcut_is_relative_and_not_duplicated(tmp_path, monkeypatch):
    directory = tmp_path / "Album001"
    directory.mkdir()
    monkeypatch.setattr(directory_shortcuts.sys, "platform", "linux")

    assert directory_shortcuts.ensure_directory_shortcut(directory)
    shortcut = directory / "Album001.lnk"
    assert shortcut.is_symlink()
    assert Path(shortcut.readlink()) == Path(".")
    assert shortcut.resolve() == directory.resolve()
    assert not directory_shortcuts.ensure_directory_shortcut(directory)
    assert shortcut.is_symlink()


@pytest.mark.skipif(sys.platform == "win32", reason="Linux symlink behavior")
def test_existing_linux_shortcut_is_never_overwritten(tmp_path, monkeypatch):
    directory = tmp_path / "Album001"
    directory.mkdir()
    shortcut = directory / "Album001.lnk"
    shortcut.write_text("keep", encoding="utf-8")
    monkeypatch.setattr(directory_shortcuts.sys, "platform", "linux")

    assert not directory_shortcuts.ensure_directory_shortcut(directory)
    assert shortcut.read_text(encoding="utf-8") == "keep"


def test_shortcut_is_not_created_for_missing_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(directory_shortcuts.sys, "platform", "linux")

    assert not directory_shortcuts.ensure_directory_shortcut(tmp_path / "missing")


def test_windows_shortcut_uses_native_shell_link_without_overwriting(
    tmp_path, monkeypatch
):
    directory = tmp_path / "Album001"
    directory.mkdir()
    calls = []
    monkeypatch.setattr(directory_shortcuts.sys, "platform", "win32")

    class FakeStartupInfo:
        dwFlags = 0
        wShowWindow = None

    monkeypatch.setattr(
        directory_shortcuts.subprocess, "STARTUPINFO", FakeStartupInfo, raising=False
    )
    monkeypatch.setattr(
        directory_shortcuts.subprocess, "STARTF_USESHOWWINDOW", 1, raising=False
    )
    monkeypatch.setattr(directory_shortcuts.subprocess, "SW_HIDE", 0, raising=False)
    monkeypatch.setattr(
        directory_shortcuts.subprocess, "CREATE_NO_WINDOW", 0x08000000, raising=False
    )

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        encoded_path = re.search(
            r"FromBase64String\('([^']+)'\)", command[-1]
        ).group(1)
        shortcut_path = Path(base64.b64decode(encoded_path).decode("utf-8"))
        shortcut_path.touch()

    monkeypatch.setattr(directory_shortcuts.subprocess, "run", fake_run)

    assert directory_shortcuts.ensure_directory_shortcut(directory)
    assert len(calls) == 1
    command, options = calls[0]
    assert command[0] == "powershell.exe"
    assert "WScript.Shell" in command[-1]
    assert options["check"] is True
    assert options["creationflags"] == 0x08000000
    assert options["startupinfo"].dwFlags & 1
    assert options["startupinfo"].wShowWindow == 0
    assert directory_shortcuts.is_directory_shortcut(directory / "Album001.lnk")
    assert not directory_shortcuts.ensure_directory_shortcut(directory)
    assert len(calls) == 1


def test_input_and_output_path_changes_create_shortcuts(qtbot, tmp_path, monkeypatch):
    created = []
    monkeypatch.setattr(
        main_window,
        "ensure_directory_shortcut",
        lambda directory: created.append(Path(directory)),
    )
    window = MainWindow()
    qtbot.addWidget(window)

    input_directory = tmp_path / "source"
    output_directory = tmp_path / "destination"
    input_directory.mkdir()
    output_directory.mkdir()
    input_edit = window.findChild(QLineEdit, "lineEdit_in_1")
    output_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    assert input_edit is not None
    assert output_edit is not None

    input_edit.setText(str(input_directory))
    output_edit.setText(str(output_directory))

    assert created == [input_directory, output_directory]


def test_restored_existing_input_and_output_paths_create_shortcuts(
    qtbot, tmp_path, monkeypatch
):
    created = []
    monkeypatch.setattr(
        main_window,
        "ensure_directory_shortcut",
        lambda directory: created.append(Path(directory)),
    )
    from PySide6.QtCore import QSettings

    from mp3trackbuilder.config import APP_CONFIG
    from mp3trackbuilder.core.settings import SettingsStore
    from mp3trackbuilder.settings_keys import (
        input_directory_key,
        output_directory_key,
    )

    input_directory = tmp_path / "saved_source"
    output_directory = tmp_path / "saved_destination"
    input_directory.mkdir()
    output_directory.mkdir()
    backend = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings_store = SettingsStore(APP_CONFIG, backend)
    settings_store.set_value(input_directory_key(1), str(input_directory))
    settings_store.set_value(output_directory_key(1), str(output_directory))

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)

    assert created == [input_directory, output_directory]


def test_output_shortcut_is_ignored_by_distribution_validation(tmp_path):
    source = tmp_path / "source"
    output = tmp_path / "Album001"
    source.mkdir()
    output.mkdir()
    shortcut = output / "Album001.lnk"
    if sys.platform == "win32":
        shortcut.write_text("shortcut", encoding="utf-8")
    else:
        shortcut.symlink_to(".")

    result = preview_mp3_distribution([source], [output], 1)

    assert result.copied_total == 0


def test_output_shortcut_is_ignored_by_cleanup_and_preserved(
    qtbot, monkeypatch, tmp_path
):
    from mp3trackbuilder.ui import main_window

    output = tmp_path / "Album001"
    output.mkdir()
    shortcut = output / "Album001.lnk"
    if sys.platform == "win32":
        shortcut.write_text("shortcut", encoding="utf-8")
    else:
        shortcut.symlink_to(".")
    window = MainWindow()
    qtbot.addWidget(window)
    line_edit = window.findChild(QLineEdit, "lineEdit_out_1")
    clean_button = window.findChild(QPushButton, "pushButton_clean")
    assert line_edit is not None
    assert clean_button is not None
    line_edit.setText(str(output))
    window._update_clean_button_state()
    assert not clean_button.isEnabled()

    content_file = output / "track.mp3"
    content_file.write_text("audio", encoding="utf-8")
    window._update_clean_button_state()
    assert clean_button.isEnabled()
    monkeypatch.setattr(
        main_window.QMessageBox,
        "question",
        lambda *args: main_window.QMessageBox.StandardButton.Yes,
    )
    monkeypatch.setattr(main_window.QMessageBox, "information", lambda *args: None)

    clean_button.click()

    assert shortcut.exists()
    assert not content_file.exists()
