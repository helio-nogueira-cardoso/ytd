; Build with: iscc /DAppVersion=2.0.0 /DAppArch=x64 packaging\windows\ytd.iss
[Setup]
AppId={{7C0B7E0E-5B0B-4D53-9B6C-7C1E2B0D9A41}
AppName=YTD
AppVersion={#AppVersion}
AppPublisher=Hélio Nogueira Cardoso
AppPublisherURL=https://github.com/helio-nogueira-cardoso/ytd
DefaultDirName={autopf}\YTD
DefaultGroupName=YTD
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
#if AppArch == "arm64"
ArchitecturesAllowed=arm64
ArchitecturesInstallIn64BitMode=arm64
#else
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
#endif
OutputDir=..\..\dist
OutputBaseFilename=YTD-{#AppVersion}-windows-{#AppArch}-setup
UninstallDisplayIcon={app}\ytd.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "pt"; MessagesFile: "compiler:Languages\Portuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\..\dist\ytd\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\YTD"; Filename: "{app}\ytd.exe"
Name: "{autodesktop}\YTD"; Filename: "{app}\ytd.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ytd.exe"; Description: "{cm:LaunchProgram,YTD}"; Flags: nowait postinstall skipifsilent
