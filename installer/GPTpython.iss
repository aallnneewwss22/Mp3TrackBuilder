; GPTpython Windows installer
; The application executable is built by PyInstaller from packaging/gptpython.spec.

#define AppName "GPTpython"
#ifndef AppVersion
#define AppVersion "0.2.0"
#endif
#define Publisher "aallnneewwss22"
#define AppExeName "GPTpython.exe"

[Setup]
AppId={{8F9C2B61-4B77-4C5A-9E2D-2F6A8C3D7B10}}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#Publisher}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\{#AppExeName}
OutputDir=..\Output
OutputBaseFilename=GPTpython-installer
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"; GroupDescription: "Raccourcis supplémentaires :"; Flags: unchecked

[Files]
Source: "..\dist\{#AppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "Lancer GPTpython"; Flags: postinstall nowait skipifsilent
