[Setup]
AppId={{A17D2C1A-7D55-4B82-9D5C-0A5E0E000001}
AppName=AI-OS Preview
AppVersion=0.2.0
AppPublisher=AI-OS Project
DefaultDirName={localappdata}\Programs\AI-OS Preview
DefaultGroupName=AI-OS Preview
DisableProgramGroupPage=yes
OutputDir=installer-output
OutputBaseFilename=AI-OS-Preview-Full-Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\AI-OS-Preview.exe

[Files]
Source: "dist\AI-OS-Preview.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "runtime\AI-OS-Live-amd64.iso"; DestDir: "{app}\runtime"; Flags: ignoreversion
Source: "runtime\qemu\*"; DestDir: "{app}\runtime\qemu"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительные действия:";

[Icons]
Name: "{autoprograms}\AI-OS Preview"; Filename: "{app}\AI-OS-Preview.exe"
Name: "{autodesktop}\AI-OS Preview"; Filename: "{app}\AI-OS-Preview.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\AI-OS-Preview.exe"; Description: "Запустить AI-OS Preview"; Flags: postinstall nowait skipifsilent
