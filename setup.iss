[Setup]
AppName=MoneyLiveTranslator
AppVersion=2.8.1
AppPublisher=MoneyMitchStudios
DefaultDirName={autopf}\MoneyLiveTranslator
DefaultGroupName=MoneyLiveTranslator
OutputDir=installer
OutputBaseFilename=MoneyLiveTranslator_Setup_2.8.1
SetupIconFile=logo.ico
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Languages]
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"

[Tasks]
Name: "desktopicon"; Description: "Utwórz skrót na pulpicie"; GroupDescription: "Dodatkowe ikony:"

[Files]
Source: "dist\MoneyLiveTranslator\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\MoneyLiveTranslator"; Filename: "{app}\MoneyLiveTranslator.exe"
Name: "{autodesktop}\MoneyLiveTranslator"; Filename: "{app}\MoneyLiveTranslator.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\MoneyLiveTranslator.exe"; Description: "Uruchom MoneyLiveTranslator"; Flags: nowait postinstall skipifsilent
