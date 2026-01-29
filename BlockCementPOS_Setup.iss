[Setup]
; Basic application information
AppName=Block & Cement POS
AppVersion=1.0.0
AppPublisher=Your Company Name
AppPublisherURL=https://yourwebsite.com
AppSupportURL=https://yourwebsite.com/support
AppUpdatesURL=https://yourwebsite.com/updates
DefaultDirName={autopf}\BlockCementPOS
DefaultGroupName=Block & Cement POS
AllowNoIcons=yes
LicenseFile=
InfoBeforeFile=
InfoAfterFile=
OutputDir=installer_output
OutputBaseFilename=BlockCementPOS_Setup
SetupIconFile=ico.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64

; Visual customization
WizardImageFile=
WizardSmallImageFile=ico.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked; OnlyBelowVersion: 6.1; Check: not IsAdminInstallMode

[Files]
; Main executable
Source: "dist\BlockCementPOS.exe"; DestDir: "{app}"; Flags: ignoreversion

; Database file
Source: "blocks_cement.db"; DestDir: "{app}"; Flags: ignoreversion

; Icon files
Source: "ico.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "ico.png"; DestDir: "{app}"; Flags: ignoreversion

; Documentation
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "PRODUCTION_READY_SUMMARY.md"; DestDir: "{app}"; Flags: ignoreversion; DestName: "Production_Summary.md"

; Requirements file (for reference)
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Start Menu shortcuts
Name: "{group}\Block & Cement POS"; Filename: "{app}\BlockCementPOS.exe"; IconFilename: "{app}\ico.ico"
Name: "{group}\{cm:UninstallProgram,Block & Cement POS}"; Filename: "{uninstallexe}"

; Desktop shortcut (optional)
Name: "{autodesktop}\Block & Cement POS"; Filename: "{app}\BlockCementPOS.exe"; IconFilename: "{app}\ico.ico"; Tasks: desktopicon

; Quick Launch shortcut (optional)
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\Block & Cement POS"; Filename: "{app}\BlockCementPOS.exe"; IconFilename: "{app}\ico.ico"; Tasks: quicklaunchicon

[Run]
; Option to run the application after installation
Filename: "{app}\BlockCementPOS.exe"; Description: "{cm:LaunchProgram,Block & Cement POS}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Clean up any files created during runtime
Type: files; Name: "{app}\pos.log"
Type: files; Name: "{app}\blocks_cement.db-shm"
Type: files; Name: "{app}\blocks_cement.db-wal"
Type: files; Name: "{app}\*.xlsx"
Type: files; Name: "{app}\*.csv"

[Code]
// Custom code for advanced installer behavior
function GetUninstallString(): String;
var
  sUnInstPath: String;
  sUnInstallString: String;
begin
  sUnInstPath := ExpandConstant('Software\Microsoft\Windows\CurrentVersion\Uninstall\{#emit SetupSetting("AppId")}_is1');
  sUnInstallString := '';
  if not RegQueryStringValue(HKLM, sUnInstPath, 'UninstallString', sUnInstallString) then
    RegQueryStringValue(HKCU, sUnInstPath, 'UninstallString', sUnInstallString);
  Result := sUnInstallString;
end;

function IsUpgrade(): Boolean;
begin
  Result := (GetUninstallString() <> '');
end;

function UnInstallOldVersion(): Integer;
var
  sUnInstallString: String;
  iResultCode: Integer;
begin
  Result := 0;
  sUnInstallString := GetUninstallString();
  if sUnInstallString <> '' then begin
    sUnInstallString := RemoveQuotes(sUnInstallString);
    if Exec(sUnInstallString, '/SILENT /NORESTART /SUPPRESSMSGBOXES','', SW_HIDE, ewWaitUntilTerminated, iResultCode) then
      Result := 3
    else
      Result := 2;
  end else
    Result := 1;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep=ssInstall) then
  begin
    if (IsUpgrade()) then
    begin
      UnInstallOldVersion();
    end;
  end;
end;
