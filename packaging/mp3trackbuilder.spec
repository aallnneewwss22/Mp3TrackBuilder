# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

project_root = Path(SPECPATH).parent
src_path = project_root / "src"
entry_point = src_path / "mp3trackbuilder" / "__main__.py"
ui_directory = src_path / "mp3trackbuilder" / "ui"
main_ui_file = ui_directory / "main_window.ui"
report_ui_file = ui_directory / "distribution_report_dialog.ui"

if not entry_point.exists():
    raise FileNotFoundError(f"PyInstaller entry point not found: {entry_point}")
for ui_file in (main_ui_file, report_ui_file):
    if not ui_file.exists():
        raise FileNotFoundError(f"Qt Designer UI file not found: {ui_file}")


a = Analysis(
    [str(entry_point)],
    pathex=[str(src_path)],
    binaries=[],
    datas=[
        (str(main_ui_file), "mp3trackbuilder/ui"),
        (str(report_ui_file), "mp3trackbuilder/ui"),
    ],
    hiddenimports=[
        "PySide6",
        "PySide6.QtUiTools",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Mp3TrackBuilder",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
)
