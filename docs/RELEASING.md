# Releasing Electronics Calculator

## 1. Update the version

Keep these values the same for a release:

- `VERSION`
- `APP_VERSION` in `toolkit/paths.py`
- `MyAppVersion` in `installer.iss`
- Version values in `packaging/version_info.txt`
- Heading in `RELEASE_NOTES.md`

## 2. Verify the source

```powershell
python -m unittest discover -s tests -v
```

## 3. Build the release executable

From a normal Command Prompt or PowerShell window:

```powershell
.\build.bat
```

Output:

```text
dist\Electronics Calculator.exe
```

Build and test the console-enabled diagnostic executable:

```powershell
.\build_debug.bat
.\dist\debug\Electronics Calculator Debug.exe --self-test
```

## 4. Build the Windows installer

Install Inno Setup 6, then either open `installer.iss` in the Inno Setup
Compiler and click Build, or run:

```powershell
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" installer.iss
```

If Inno Setup was installed system-wide, use
`C:\Program Files (x86)\Inno Setup 6\ISCC.exe` instead.

Output:

```text
dist\installer\ElectronicsCalculator-Setup-2.0.0.exe
```

## 5. Generate checksums

```powershell
$files = @(
    "dist\Electronics Calculator.exe",
    "dist\installer\ElectronicsCalculator-Setup-2.0.0.exe"
)
$lines = foreach ($file in $files) {
    $hash = (Get-FileHash $file -Algorithm SHA256).Hash.ToLower()
    "$hash  $(Split-Path $file -Leaf)"
}
$lines | Set-Content "dist\SHA256SUMS.txt" -Encoding ascii
```

Attach `dist\SHA256SUMS.txt` to the release and put the hashes in the GitHub
release description.

## 6. Publish the GitHub release

1. Commit the source and documentation changes.
2. Create and push a tag such as `v2.0.0`.
3. Open the repository's Releases page and choose **Draft a new release**.
4. Select the tag, use `RELEASE_NOTES.md` as the description, and attach:
   - `Electronics Calculator.exe`
   - `ElectronicsCalculator-Setup-2.0.0.exe`
   - `SHA256SUMS.txt`
5. Publish the release only after the downloaded assets have been tested.

## 7. Final packaging checks

- Double-click the EXE from Explorer and from a folder containing spaces.
- Test a user-data path and an installation path containing Arabic characters.
- Confirm `%LOCALAPPDATA%\ElectronicsCalculator\components.db` persists.
- Confirm the log file is created at
  `%LOCALAPPDATA%\ElectronicsCalculator\logs\app.log`.
- Test the Desktop and Start Menu shortcuts from the installer.
- Test the uninstaller and confirm it removes the application and shortcuts.

