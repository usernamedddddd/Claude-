; Inno Setup script for AIM.AI V3 (https://jrsoftware.org/isinfo.php).
; Build the app first (build_windows.bat), then compile this file with ISCC.exe.
; Installs per user (no admin rights) and never touches %APPDATA%\AIM_AI_V3, so
; uninstalling or upgrading keeps your sessions, lineups and notes.

#define AppName "AIM.AI V3"
#define AppVersion "3.0.0"

[Setup]
AppId={{6D91D292-A6F9-4423-8FF8-0FE761349ABB}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=AIM.AI
DefaultDirName={localappdata}\Programs\AIM.AI V3
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=AIM_AI_V3_Setup
SetupIconFile=..\assets\aimai.ico
UninstallDisplayIcon={app}\AIM_AI_V3.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"

[Files]
Source: "..\dist\AIM_AI_V3\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\AIM_AI_V3.exe"
Name: "{group}\Uninstall {#AppName}"; Filename: "{uninstallexe}"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\AIM_AI_V3.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\AIM_AI_V3.exe"; Description: "Start {#AppName}"; Flags: nowait postinstall skipifsilent
