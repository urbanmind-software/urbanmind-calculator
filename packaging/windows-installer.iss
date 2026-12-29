[Setup]
AppId=UrbanMindScientificCalculator
AppName=UrbanMind Calculator
AppVersion=0.3.0-rc1
DefaultDirName={localappdata}\Programs\UrbanMind Calculator
DefaultGroupName=UrbanMind Calculator
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=UrbanMindCalculator-0.3.0-rc1-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\UrbanMindCalculator.exe
[Files]
Source: "..\dist\UrbanMindCalculator.exe"; DestDir: "{app}"; Flags: ignoreversion
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked
[Icons]
Name: "{group}\UrbanMind Calculator"; Filename: "{app}\UrbanMindCalculator.exe"
Name: "{autodesktop}\UrbanMind Calculator"; Filename: "{app}\UrbanMindCalculator.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\UrbanMindCalculator.exe"; Description: "Abrir calculadora"; Flags: nowait postinstall skipifsilent
