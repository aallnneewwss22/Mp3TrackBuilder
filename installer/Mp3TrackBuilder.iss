; Mp3TrackBuilder Windows installer
; The application executable is built by PyInstaller from packaging/mp3trackbuilder.spec.

#define AppName "Mp3TrackBuilder"
#ifndef AppVersion
#define AppVersion "0.2.0"
#endif
#define Publisher "aallnneewwss22"
#define AppExeName "Mp3TrackBuilder.exe"

[Setup]
AppId={{9E33F9BC-5618-4AF2-93BF-31D9BB6FB7FB}}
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
OutputBaseFilename=Mp3TrackBuilder-installer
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
Filename: "{app}\{#AppExeName}"; Description: "Lancer Mp3TrackBuilder"; Flags: postinstall nowait skipifsilent
