# Electronics Calculator v2.0.0

Release date: 2026-12-05

## Summary

Electronics Calculator is an offline Windows engineering toolkit with 53
calculators, 3 embedded-system reference pages, 12 engineering reference topics,
live circuit diagrams, calculation history, favorites, CSV/PDF export, and a
local SQLite component database.

## Highlights

- Modern dark and light engineering interface.
- Circuit Basics, Passive Components, Semiconductors, Operational Amplifiers,
  Circuit Analysis, and Embedded Systems categories.
- Interactive Matplotlib diagrams and waveforms.
- Writable user data stored in `%LOCALAPPDATA%\ElectronicsCalculator`.
- Standalone Windows build requires no separate Python installation.
- Installer with Desktop and Start Menu shortcuts and a registered uninstaller.

## Packaging fixes

- User data no longer depends on the current working directory.
- SQLite is copied from a read-only bundled seed on first launch, then persists
  in the user's local application-data folder.
- Exports default to the writable user-data folder.
- Startup failures are written to `%LOCALAPPDATA%\ElectronicsCalculator\logs\app.log`
  and shown in a Windows error dialog.
- Tcl/Tk, CustomTkinter assets, Matplotlib data, icon, and seed database are
  included in the PyInstaller build.
- The PyInstaller spec now stops a broken build if Python cannot load Tcl/Tk,
  instead of silently producing an EXE without CustomTkinter support.
- Diagnostic console output no longer crashes on legacy Windows code pages.

## Installation

### Windows installer (recommended)

1. Download `ElectronicsCalculator-Setup-2.0.0.exe`.
2. Run the installer and approve the administrator prompt.
3. Launch from the Desktop or Start Menu.

### Standalone executable

1. Download `Electronics Calculator.exe`.
2. Place it in any normal writable folder.
3. Double-click it. Python is not required.

No terminal or separate Python installation is needed for either package.

## Verification performed

- `python -m unittest discover -s tests -v`: 88 tests passed.
- Packaged debug `--self-test`: passed from a path containing spaces and Arabic characters.
- Frozen self-test: 51-component SQLite database, persistence, PDF export, icon,
  Tcl/Tk assets, representative formulas, and all 56 pages passed.
- Release EXE: launched directly from a different working directory, displayed
  the correct window, remained responsive, and closed cleanly.
- Release EXE: Windows GUI subsystem confirmed; no console window.
- Installer: compiled successfully with Inno Setup 6.7.3.
- Installer: current-user installation into a path with spaces and Arabic
  characters succeeded; Desktop and Start Menu shortcuts launched the app.
- Uninstaller: removed files and both shortcuts successfully.

## Known limitations

- The calculators use ideal engineering models and are not a SPICE simulator.
- Component ratings, pinouts, and datasheet URLs that are not verified are shown
  as unavailable; the application does not invent technical specifications.
- Public binaries are not code-signed. Windows SmartScreen may show a warning.
- The default `Program Files` installation is configured for administrators. A
  per-user Unicode-path install was exercised during this test; the elevated
  Program Files path was not exercised in this non-administrator environment.
- The installer build requires Inno Setup 6.7.3 or a compatible Inno Setup 6.x release.

## Download verification

Use the SHA-256 values in `SHA256SUMS.txt` attached to the GitHub release:

```powershell
Get-FileHash ".\Electronics Calculator.exe" -Algorithm SHA256
Get-FileHash ".\ElectronicsCalculator-Setup-2.0.0.exe" -Algorithm SHA256
```
