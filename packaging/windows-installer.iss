[Setup]
AppId=UrbanMindScientificCalculator
AppName=UrbanMind Scientific Calculator
AppVersion=0.2.0
DefaultDirName={localappdata}\Programs\UrbanMind Calculator
DefaultGroupName=UrbanMind Calculator
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=UrbanMindCalculator-0.2.0-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\UrbanMindCalculator.exe
[Files]
Source: "..\dist\UrbanMindCalculator.exe"; DestDir: "{app}"; Flags: ignoreversion
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked
[Icons]
Name: "{group}\UrbanMind Scientific Calculator"; Filename: "{app}\UrbanMindCalculator.exe"
Name: "{autodesktop}\UrbanMind Scientific Calculator"; Filename: "{app}\UrbanMindCalculator.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\UrbanMindCalculator.exe"; Description: "Abrir calculadora"; Flags: nowait postinstall skipifsilent
