; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{F8F78680-7E22-5734-94B1-9F5E2352D21B}
AppName=LED Wrestling
AppVersion={#AppVersion}
AppVerName=LED Wrestling {#AppVersion}
DefaultDirName={autopf}\LED Wrestling
DefaultGroupName=LED Wrestling
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDWrestlingSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDWrestling.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDWrestling\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Wrestling"; Filename: "{app}\LEDWrestling.exe"
Name: "{autodesktop}\LED Wrestling"; Filename: "{app}\LEDWrestling.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDWrestling.exe"; Description: "&Play LED Wrestling now"; Flags: nowait postinstall skipifsilent
