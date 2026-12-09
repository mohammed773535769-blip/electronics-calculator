# Electronics Calculator

[![Release](https://img.shields.io/github/v/release/mohammed773535769-blip/electronics-calculator?style=flat-square)](https://github.com/mohammed773535769-blip/electronics-calculator/releases)
[![License](https://img.shields.io/github/license/mohammed773535769-blip/electronics-calculator?style=flat-square)](https://github.com/mohammed773535769-blip/electronics-calculator/blob/main/LICENSE)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=flat-square&logo=python)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-blue?style=flat-square)

**A modern offline engineering toolkit for electronics, electrical engineering, mechatronics, and embedded systems.**

Electronics Calculator is a cross-platform desktop application built with Python,
CustomTkinter, Matplotlib, NumPy, SQLite, and ReportLab. It combines practical
circuit calculators, live diagrams, engineering references, a local component
reference database, calculation history, favorites, and PDF/CSV export in one
offline application.

Version: **2.0.0** | License: **MIT** | Platform: **Windows / Linux** (cross-platform)

![Electronics Calculator dashboard](docs/screenshots/dashboard-dark.png)

## Download and Install

### Option 1: Windows installer (recommended)

1. Open the repository's **Releases** page.
2. Download `ElectronicsCalculator-Setup-2.0.0.exe`.
3. Run the installer. It installs under `Program Files` by default.
4. The Desktop shortcut is selected by default, and a Start Menu shortcut is
   always created.
5. Launch **Electronics Calculator** from the Desktop or Start Menu.

Python is **not required** for the installed application.

### Option 2: Standalone executable

1. Download `Electronics Calculator.exe` from the Releases page.
2. Place it in any normal writable folder.
3. Double-click it. No terminal is needed.

The EXE is a single-file PyInstaller application. Windows may briefly show a
SmartScreen warning because public code signing is not included. Verify the
download with `SHA256SUMS.txt` before running it.

## Screenshots

| Dark dashboard | Light theme |
|---|---|
| ![Dark dashboard](docs/screenshots/dashboard-dark.png) | ![Light dashboard](docs/screenshots/dashboard-light.png) |

| Voltage divider with circuit diagram | Local component database |
|---|---|
| ![Voltage divider](docs/screenshots/voltage-divider.png) | ![Component database](docs/screenshots/component-database.png) |

## Highlights

- Modern dark engineering theme with an optional light theme.
- Sidebar navigation, dashboard, category pages, search, and a status bar.
- 53 calculators plus 3 embedded-system reference pages.
- Units, validation messages, Reset and Calculate controls, and highlighted results.
- Step-by-step explanations, formulas, and engineering assumptions.
- Live Matplotlib circuit diagrams, component drawings, and waveforms.
- Persistent history and favorites stored in SQLite.
- Copy results, export a result to PDF, and export history to CSV.
- 51 local component reference entries across 11 categories.
- 12 engineering reference topics available offline.

## Calculator Catalog

### Circuit Basics

Ohm's Law, Power Calculator, Voltage Divider, Current Divider, LED Resistor,
555 Timer, Frequency and Period Converter, and Unit Converter.

### Passive Components

Resistor Calculator, Capacitor Calculator, Series and Parallel Network, Resistor
Color Code (3, 4, 5, and 6 bands), Capacitor Code Decoder, RC Time Constant, RL
Time Constant, RLC Resonance, Capacitive Reactance, Inductive Reactance, and
Decibel Calculator (dB and dBm).

### Semiconductors

Zener Diode, BJT Biasing, MOSFET Gate Resistor, Transistor Base Resistor, Diode
Series Resistor, and Voltage Regulator.

### Operational Amplifiers

Inverting Amplifier, Non-Inverting Amplifier, Voltage Follower, Summing
Amplifier, Differential Amplifier, and Gain Calculator.

### Circuit Analysis

Impedance, Kirchhoff's Voltage Law, Kirchhoff's Current Law, Thevenin Equivalent,
Norton Equivalent, Star-Delta Transformation, Delta-Star Transformation, Voltage
Drop, Wire Size, and Battery Life Estimator.

### Embedded Systems

ADC Resolution, DAC Resolution, PWM Frequency, PWM Duty Cycle, Timer Prescaler,
UART Baud Rate, I2C Address, Logic Gates, Arduino Resistor, Binary/Decimal/Hex
Converter, Bitwise Operations, and Clock Frequency Converter. Reference pages
also cover UART configuration, I2C addresses, and logic-gate truth tables.

## User Data and Logs

The installed folder is read-only application storage. User changes are kept in:

```text
%LOCALAPPDATA%\ElectronicsCalculator\
|-- components.db       Persistent SQLite history, favorites, preferences, and components
|-- exports\            Default folder for PDF and CSV exports
`-- logs\app.log        Rotating startup and runtime log
```

On first launch, the bundled seed database is copied to `components.db`. Later
launches reuse that file, so history, favorites, theme choice, and component
changes survive restarts. The application never writes into its installation
folder, so it works from shortcuts, different working directories, paths with
spaces, and paths containing Arabic or other Unicode characters.

## Run from Source

Requirements:

- Windows 10 or Windows 11 (64-bit).
- Python 3.11 or newer, including Tkinter/Tcl-Tk (Python 3.12 recommended).

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks virtual-environment activation, run its Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

`withTK.py` is kept as a compatibility launcher. `app.py`, `calculators.py`, and
`firestCode.py` are preserved from the original project; `main.py` is the current
entry point.

## Build the Windows Executable

Install Python with Tk support, then run from the project folder:

```powershell
.\build.bat
```

The script installs build dependencies, runs the automated tests, removes old
build output, creates the executable, and checks that it exists.

```text
dist\Electronics Calculator.exe              Windowed release build
dist\debug\Electronics Calculator Debug.exe  Console diagnostic build
```

Build the debug executable separately when troubleshooting:

```powershell
.\build_debug.bat
```

Run packaged diagnostics from any folder:

```powershell
& "C:\path\to\dist\debug\Electronics Calculator Debug.exe" --self-test
```

The self-test checks SQLite initialization and persistence, a Unicode path,
representative formulas, PDF export, bundled assets, and all 56 UI pages.

## Build the Windows Installer

Install [Inno Setup 6](https://jrsoftware.org/isinfo.php), then compile:

```powershell
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" installer.iss
```

If Inno Setup is installed system-wide, use:

```powershell
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
```

Output:

```text
dist\installer\ElectronicsCalculator-Setup-2.0.0.exe
```

The installer creates a Start Menu shortcut, offers a Desktop shortcut, registers
an uninstaller, and includes the application icon and version metadata.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The suite covers the preserved original formulas, added calculator formulas,
known engineering examples, invalid and boundary inputs, units, color codes,
SQLite history/favorites/preferences/components, PDF and CSV exports, search,
themes, and every UI page. GUI tests are skipped only when Tk cannot be loaded.

## Project Structure

```text
ElectronicsCalculator/
|-- main.py, withTK.py              Current launchers
|-- app.py, calculators.py          Original GUI and calculators, preserved
|-- firestCode.py                   Original command-line reference program
|-- requirements.txt                Runtime dependencies
|-- requirements-build.txt          PyInstaller build dependencies
|-- build.bat, build_debug.bat      Windows build scripts
|-- installer.iss                   Inno Setup installer definition
|-- VERSION, RELEASE_NOTES.md       Release metadata
|-- LICENSE                         MIT license
|-- assets/                         Icon and application artwork
|-- database/
|   |-- db_manager.py               SQLite storage and first-run seeding
|   `-- components.db               Bundled read-only seed database
|-- packaging/
|   |-- ElectronicsCalculator.spec   PyInstaller configuration
|   |-- pyi_runtime.py               Frozen-mode runtime paths
|   `-- version_info.txt             Windows EXE version metadata
|-- toolkit/
|   |-- paths.py                     Source and frozen path handling
|   |-- runtime.py                   Tcl/Tk environment setup
|   |-- bootstrap.py                 Startup, logging, and diagnostics
|   |-- error_reporting.py           Error log and Windows error dialog
|   |-- self_test.py                 Frozen-mode diagnostic checks
|   |-- catalog.py, models.py        Tool catalog and data models
|   |-- units.py                     Unit conversion and formatting
|   |-- reference.py                 Offline engineering references
|   |-- visuals.py                   Matplotlib circuit drawings and waveforms
|   |-- exports.py                   PDF and CSV exporters
|   |-- formulas/                    Engineering formula modules
|   `-- ui/                          Dashboard, sidebar, pages, theme, widgets
|-- docs/
|   |-- RELEASING.md                 Release checklist
|   |-- RELEASE_NOTES_TEMPLATE.md    Template for future releases
|   `-- screenshots/                 README screenshots
|-- tests/                           Automated tests
|-- tools/                           Screenshot helper
`-- exports/                         Placeholder for local exports
```

## Engineering Accuracy

- The original formulas in `calculators.py` are preserved.
- Unit choices are converted to SI base units before calculation.
- Inputs are validated, and division by zero and impossible values are reported.
- Every result includes a unit and uses suitable engineering formatting.
- Diagrams explain calculations; they are not SPICE simulations and do not model
  parasitic elements, component tolerance, temperature drift, or PCB layout.
- Component specifications that were not verified are clearly marked as
  unverified or unavailable. The project does not invent datasheet data.
- These tools are for learning, estimation, and preliminary design. Independently
  verify safety-critical, mains-voltage, thermal, and production designs.

## Known Limitations

- Release binaries are unsigned, so Windows SmartScreen may warn on first launch.
- The installer is built with Inno Setup, which is a build-time dependency and is
  not required by end users.
- The application is Windows-focused and targets 64-bit Windows 10/11.
- Internet access is not required for calculators or reference data.

## Release and License

See `RELEASE_NOTES.md` for this version's notes and `docs/RELEASING.md` for the
release checklist. The project is released under the MIT License; see `LICENSE`.
