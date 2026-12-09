"""SQLite storage for history, favorites, preferences, and components."""

from __future__ import annotations

from contextlib import contextmanager
import json
import logging
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from toolkit.paths import bundled_database_path, user_database_path


LOGGER = logging.getLogger(__name__)


COMPONENT_SEED = [
    # Resistors
    ("Resistors", "Carbon film resistor", None,
     "General-purpose through-hole resistor with a carbon film element.",
     None, None, None, "2 leads; non-polarized",
     "Current limiting, pull-up/pull-down, bias networks", None, 0,
     "Unverified reference entry. Check tolerance, power rating, and voltage rating in the datasheet."),
    ("Resistors", "Metal film resistor", None,
     "General-purpose through-hole resistor with a metal film element.",
     None, None, None, "2 leads; non-polarized",
     "Precision dividers, filters, signal conditioning", None, 0,
     "Unverified reference entry. Check tolerance and temperature coefficient in the datasheet."),
    ("Resistors", "SMD thick-film resistor", None,
     "Surface-mount resistor family used on modern circuit boards.",
     None, None, None, "2 terminals; package size varies",
     "Dense PCB assemblies, pull-ups, series termination", None, 0,
     "Unverified reference entry. Package and power rating vary by size."),
    ("Resistors", "Wirewound resistor", None,
     "Power resistor family using a resistive wire winding.",
     None, None, None, "2 leads; non-polarized",
     "Load banks, power supplies, current sensing", None, 0,
     "Unverified reference entry. Confirm inductance and surge ratings for the chosen part."),

    # Capacitors
    ("Capacitors", "Ceramic capacitor", None,
     "Ceramic dielectric capacitor family for decoupling and filtering.",
     None, None, None, "2 leads; non-polarized",
     "Decoupling, bypass, coupling, timing", None, 0,
     "Unverified reference entry. Dielectric class and voltage rating must be checked."),
    ("Capacitors", "Aluminum electrolytic capacitor", None,
     "Polarized electrolytic capacitor family for bulk energy storage.",
     None, None, None, "2 leads; observe polarity",
     "Power-supply smoothing, bulk decoupling, audio coupling", None, 0,
     "Unverified reference entry. Verify polarity, ripple current, and lifetime."),
    ("Capacitors", "Film capacitor", None,
     "Film dielectric capacitor family used in stable and pulse circuits.",
     None, None, None, "2 leads; usually non-polarized",
     "Filtering, snubbers, audio, pulse applications", None, 0,
     "Unverified reference entry. Verify dielectric, voltage, and pulse ratings."),
    ("Capacitors", "Tantalum capacitor", None,
     "Polarized tantalum capacitor family used where compact capacitance is needed.",
     None, None, None, "2 leads; observe polarity",
     "Compact decoupling and low-frequency filtering", None, 0,
     "Unverified reference entry. Tantalum parts require careful voltage and surge derating."),

    # Inductors
    ("Inductors", "Axial inductor", None,
     "Through-hole inductor family with an axial lead package.",
     None, None, None, "2 leads; non-polarized",
     "Filters, RF chokes, energy storage", None, 0,
     "Unverified reference entry. Check saturation current, DC resistance, and SRF."),
    ("Inductors", "Toroidal inductor", None,
     "Inductor wound on a toroidal core for lower radiated field.",
     None, None, None, "2 leads; non-polarized",
     "Power converters, EMI filters, energy storage", None, 0,
     "Unverified reference entry. Core material and saturation current are part-specific."),
    ("Inductors", "SMD power inductor", None,
     "Surface-mount inductor family for switched-mode power supplies.",
     None, None, None, "2 terminals; package size varies",
     "Buck/boost converters, filtering, portable electronics", None, 0,
     "Unverified reference entry. Verify saturation current and thermal rating."),

    # Diodes
    ("Diodes", "1N4148", "1N4148",
     "Small-signal silicon switching diode.",
     None, None, None, "2 leads: anode and cathode; package dependent",
     "Signal switching, clamping, reverse-polarity protection", None, 0,
     "Unverified reference entry. Confirm voltage, current, and package ratings in the datasheet."),
    ("Diodes", "1N4007", "1N4007",
     "General-purpose silicon rectifier diode in the 1N400x family.",
     None, None, None, "2 leads: anode and cathode; package dependent",
     "Mains rectification, reverse protection, general rectification", None, 0,
     "Unverified reference entry. Confirm voltage, current, surge, and thermal ratings."),
    ("Diodes", "1N5819", "1N5819",
     "Schottky rectifier diode in a through-hole package.",
     None, None, None, "2 leads: anode and cathode; package dependent",
     "Low-voltage rectification and reverse protection", None, 0,
     "Unverified reference entry. Check reverse leakage and thermal behavior."),
    ("Diodes", "BAT54", "BAT54",
     "Small-signal Schottky diode family.",
     None, None, None, "2 leads; package and pin order vary",
     "Signal clamping, ORing, low-voltage switching", None, 0,
     "Unverified reference entry. Confirm the exact suffix and package pinout."),
    ("Diodes", "LED (generic)", None,
     "Light-emitting diode family; color determines forward voltage.",
     None, None, None, "2 leads: anode and cathode",
     "Indicators, illumination, optoelectronics", None, 0,
     "Unverified reference entry. Forward voltage and current rating are part-specific."),

    # Zener diodes
    ("Zener Diodes", "1N4733A", "1N4733A",
     "Zener diode in the 1N47xx through-hole family.",
     None, None, None, "2 leads: anode and cathode; package dependent",
     "Voltage reference, shunt regulation, clamping", None, 0,
     "Unverified reference entry. Zener voltage, tolerance, and power rating must be checked."),
    ("Zener Diodes", "1N4742A", "1N4742A",
     "Zener diode in the 1N47xx through-hole family.",
     None, None, None, "2 leads: anode and cathode; package dependent",
     "Shunt regulation and overvoltage protection", None, 0,
     "Unverified reference entry. Confirm the exact Zener voltage and test current."),
    ("Zener Diodes", "BZX55 series", "BZX55",
     "Through-hole Zener diode family.",
     None, None, None, "2 leads: anode and cathode; package dependent",
     "Low-power regulation and clamping", None, 0,
     "Unverified reference entry. The voltage suffix is part-specific."),

    # BJTs
    ("BJTs", "2N2222A", "2N2222A",
     "NPN bipolar junction transistor used for general switching and amplification.",
     None, None, None, "3 leads: base, collector, emitter; pin order varies",
     "Low-power switching, signal amplification, drivers", None, 0,
     "Unverified reference entry. Confirm pinout, gain group, and ratings."),
    ("BJTs", "BC547", "BC547",
     "NPN bipolar junction transistor in a small-signal package.",
     None, None, None, "3 leads: base, collector, emitter; pin order varies",
     "Signal amplification and low-power switching", None, 0,
     "Unverified reference entry. Confirm suffix, pinout, and ratings."),
    ("BJTs", "2N3904", "2N3904",
     "NPN bipolar junction transistor for general-purpose switching.",
     None, None, None, "3 leads: base, collector, emitter; pin order varies",
     "Low-power switching, signal amplification", None, 0,
     "Unverified reference entry. Confirm pinout and ratings."),
    ("BJTs", "TIP120", "TIP120",
     "NPN Darlington transistor in a power package.",
     None, None, None, "3 leads: base, collector, emitter; package dependent",
     "Relay, motor, and high-current load switching", None, 0,
     "Unverified reference entry. Check Darlington drop, gain, and thermal ratings."),
    ("BJTs", "BD139", "BD139",
     "NPN power transistor in a through-hole package.",
     None, None, None, "3 leads: base, collector, emitter; package dependent",
     "Audio and medium-power switching", None, 0,
     "Unverified reference entry. Confirm pinout, gain group, and thermal ratings."),

    # MOSFETs
    ("MOSFETs", "IRF540N", "IRF540N",
     "N-channel power MOSFET in a through-hole package.",
     None, None, None, "3 leads: gate, drain, source; package dependent",
     "Power switching, motor drivers, converters", None, 0,
     "Unverified reference entry. Verify gate threshold, RDS(on), and thermal ratings."),
    ("MOSFETs", "IRLZ44N", "IRLZ44N",
     "Logic-level N-channel power MOSFET in a through-hole package.",
     None, None, None, "3 leads: gate, drain, source; package dependent",
     "Low-voltage power switching and drivers", None, 0,
     "Unverified reference entry. Verify gate drive and RDS(on) conditions."),
    ("MOSFETs", "2N7000", "2N7000",
     "Small-signal N-channel MOSFET.",
     None, None, None, "3 leads: gate, drain, source; pin order varies",
     "Signal switching, level shifting, small loads", None, 0,
     "Unverified reference entry. Confirm pinout and gate threshold."),
    ("MOSFETs", "AO3400", "AO3400",
     "Surface-mount logic-level N-channel MOSFET.",
     None, None, None, "3 terminals: gate, drain, source; package dependent",
     "Portable electronics and low-voltage switching", None, 0,
     "Unverified reference entry. Confirm package pinout and thermal limits."),

    # Voltage regulators
    ("Voltage Regulators", "LM7805", "LM7805",
     "Three-terminal positive linear voltage regulator family.",
     None, None, None, "3 pins; pinout depends on package",
     "Simple 5 V linear supplies and local regulation", None, 0,
     "Unverified reference entry. Confirm package pinout, dropout, and thermal limits."),
    ("Voltage Regulators", "LM317", "LM317",
     "Adjustable three-terminal positive linear regulator family.",
     None, None, None, "3 pins; pinout depends on package",
     "Adjustable linear supplies and current sources", None, 0,
     "Unverified reference entry. Confirm package pinout and heatsink requirements."),
    ("Voltage Regulators", "AMS1117-3.3", "AMS1117-3.3",
     "Low-dropout positive linear regulator family.",
     None, None, None, "3 pins; pinout depends on package",
     "Local 3.3 V regulation on embedded boards", None, 0,
     "Unverified reference entry. Confirm dropout, stability, and thermal limits."),
    ("Voltage Regulators", "LM2596", "LM2596",
     "Step-down switching regulator controller family.",
     None, None, None, "Package dependent; see datasheet",
     "Buck converters and higher-efficiency supplies", None, 0,
     "Unverified reference entry. Verify inductor, diode, and thermal requirements."),

    # Operational amplifiers
    ("Operational Amplifiers", "LM741", "LM741",
     "Classic general-purpose operational amplifier.",
     None, None, None, "8-pin package; pinout depends on package",
     "Education, signal amplification, comparator experiments", None, 0,
     "Unverified reference entry. Confirm supply range, slew rate, and pinout."),
    ("Operational Amplifiers", "LM358", "LM358",
     "Dual general-purpose operational amplifier.",
     None, None, None, "8-pin package; pinout depends on package",
     "Sensor conditioning and low-power analog circuits", None, 0,
     "Unverified reference entry. Confirm package pinout and input range."),
    ("Operational Amplifiers", "TL072", "TL072",
     "Dual low-noise JFET-input operational amplifier.",
     None, None, None, "8-pin package; pinout depends on package",
     "Audio and high-impedance signal conditioning", None, 0,
     "Unverified reference entry. Confirm package pinout and supply limits."),
    ("Operational Amplifiers", "MCP6002", "MCP6002",
     "Dual rail-to-rail operational amplifier family.",
     None, None, None, "8-pin package; pinout depends on package",
     "Low-voltage embedded analog circuits", None, 0,
     "Unverified reference entry. Confirm supply range and output swing."),
    ("Operational Amplifiers", "NE5532", "NE5532",
     "Dual low-noise operational amplifier family.",
     None, None, None, "8-pin package; pinout depends on package",
     "Audio mixing and low-noise amplification", None, 0,
     "Unverified reference entry. Confirm package pinout and supply limits."),

    # Integrated circuits
    ("Integrated Circuits", "NE555", "NE555",
     "Timer integrated circuit used for delays, oscillators, and pulse generation.",
     None, None, None, "8-pin package; pinout depends on package",
     "Astable/monostable timing and PWM", None, 0,
     "Unverified reference entry. Confirm supply range and package pinout."),
    ("Integrated Circuits", "LM555", "LM555",
     "Timer integrated circuit in the 555 timer family.",
     None, None, None, "8-pin package; pinout depends on package",
     "Timing and oscillator circuits", None, 0,
     "Unverified reference entry. Confirm exact part suffix and package."),
    ("Integrated Circuits", "ATmega328P", "ATmega328P",
     "8-bit AVR microcontroller family.",
     None, None, None, "Package dependent; see datasheet",
     "Embedded control, Arduino-compatible boards", None, 0,
     "Unverified reference entry. Confirm package, clock, and supply requirements."),
    ("Integrated Circuits", "ESP32", "ESP32",
     "Wi-Fi and Bluetooth microcontroller family.",
     None, None, None, "Package dependent; see datasheet",
     "IoT, wireless control, sensor nodes", None, 0,
     "Unverified reference entry. Confirm module/part variant and antenna requirements."),
    ("Integrated Circuits", "STM32F103C8T6", "STM32F103C8T6",
     "ARM Cortex-M3 microcontroller family.",
     None, None, None, "Package dependent; see datasheet",
     "Embedded control, motor control, USB projects", None, 0,
     "Unverified reference entry. Confirm package, clock, and pinout."),
    ("Integrated Circuits", "CD4017", "CD4017",
     "Decade counter and divider integrated circuit.",
     None, None, None, "Package dependent; see datasheet",
     "Sequential LEDs, counters, simple state machines", None, 0,
     "Unverified reference entry. Confirm logic family and package pinout."),

    # Logic ICs
    ("Logic ICs", "74HC00", "74HC00",
     "Quad two-input NAND gate logic IC.",
     None, None, None, "Package dependent; see datasheet",
     "Digital logic and signal gating", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
    ("Logic ICs", "74HC02", "74HC02",
     "Quad two-input NOR gate logic IC.",
     None, None, None, "Package dependent; see datasheet",
     "Digital logic and signal gating", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
    ("Logic ICs", "74HC08", "74HC08",
     "Quad two-input AND gate logic IC.",
     None, None, None, "Package dependent; see datasheet",
     "Digital logic and signal gating", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
    ("Logic ICs", "74HC32", "74HC32",
     "Quad two-input OR gate logic IC.",
     None, None, None, "Package dependent; see datasheet",
     "Digital logic and signal gating", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
    ("Logic ICs", "74HC86", "74HC86",
     "Quad two-input XOR gate logic IC.",
     None, None, None, "Package dependent; see datasheet",
     "Parity, comparison, and digital logic", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
    ("Logic ICs", "74HC04", "74HC04",
     "Hex inverter logic IC.",
     None, None, None, "Package dependent; see datasheet",
     "Signal inversion and logic buffering", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
    ("Logic ICs", "74HC138", "74HC138",
     "Three-to-eight line decoder/demultiplexer logic IC.",
     None, None, None, "Package dependent; see datasheet",
     "Address decoding and output selection", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
    ("Logic ICs", "74HC595", "74HC595",
     "Eight-bit serial-in/parallel-out shift register with output latch.",
     None, None, None, "Package dependent; see datasheet",
     "Output expansion and LED driving", None, 0,
     "Unverified reference entry. Confirm logic family, supply, and package pinout."),
]


class DatabaseManager:
    """Small SQLite wrapper used by the desktop application."""

    def __init__(self, path=None, seed_path=None):
        self.path = Path(path).expanduser() if path else user_database_path()
        self.seed_path = Path(seed_path) if seed_path else bundled_database_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._copy_seed_database()
        self._create_tables()
        self._seed_components()
        LOGGER.info("SQLite database ready at %s", self.path)

    def _copy_seed_database(self):
        """Create the user database from the read-only bundled copy once."""
        if self.path.exists() or not self.seed_path.is_file():
            return
        try:
            shutil.copy2(self.seed_path, self.path)
            LOGGER.info("Created user database from bundled seed: %s", self.path)
        except OSError:
            LOGGER.exception(
                "Could not copy bundled database from %s to %s",
                self.seed_path,
                self.path,
            )

    @contextmanager
    def _connect(self):
        try:
            connection = sqlite3.connect(self.path)
        except sqlite3.Error:
            LOGGER.exception("Could not open SQLite database at %s", self.path)
            raise
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        except sqlite3.Error:
            LOGGER.exception("SQLite operation failed for %s", self.path)
            raise
        finally:
            connection.close()


    def _create_tables(self):
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tool_key TEXT NOT NULL,
                    title TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    inputs_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS favorites (
                    tool_key TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS components (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    name TEXT NOT NULL,
                    part_number TEXT,
                    description TEXT,
                    max_voltage TEXT,
                    max_current TEXT,
                    power_rating TEXT,
                    pin_configuration TEXT,
                    applications TEXT,
                    datasheet_url TEXT,
                    verified INTEGER NOT NULL DEFAULT 0,
                    notes TEXT
                );
                """
            )

    def _seed_components(self):
        with self._connect() as connection:
            count = connection.execute("SELECT COUNT(*) FROM components").fetchone()[0]
            if count:
                return
            connection.executemany(
                """
                INSERT INTO components (
                    category, name, part_number, description, max_voltage,
                    max_current, power_rating, pin_configuration, applications,
                    datasheet_url, verified, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                COMPONENT_SEED,
            )

    def add_history(self, tool_key, title, summary, inputs, result):
        payload = {
            "rows": result.rows,
            "steps": result.steps,
            "assumptions": result.assumptions,
            "values": result.values,
        }
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO history
                (tool_key, title, summary, inputs_json, result_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    tool_key,
                    title,
                    summary,
                    json.dumps(inputs, ensure_ascii=False, default=str),
                    json.dumps(payload, ensure_ascii=False, default=str),
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )

    def get_history(self, limit=100):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

    def clear_history(self):
        with self._connect() as connection:
            connection.execute("DELETE FROM history")

    def history_count(self):
        with self._connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM history").fetchone()[0]

    def is_favorite(self, tool_key):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM favorites WHERE tool_key = ?", (tool_key,)
            ).fetchone()
        return row is not None

    def toggle_favorite(self, tool_key):
        if self.is_favorite(tool_key):
            with self._connect() as connection:
                connection.execute("DELETE FROM favorites WHERE tool_key = ?", (tool_key,))
            return False
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO favorites (tool_key, created_at) VALUES (?, ?)",
                (tool_key, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            )
        return True

    def favorite_keys(self):
        with self._connect() as connection:
            rows = connection.execute("SELECT tool_key FROM favorites").fetchall()
        return {row["tool_key"] for row in rows}

    def set_preference(self, key, value):
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO preferences (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, str(value)),
            )

    def get_preference(self, key, default=None):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT value FROM preferences WHERE key = ?", (key,)
            ).fetchone()
        return row["value"] if row else default

    def get_components(self, category=None, search=""):
        query = "SELECT * FROM components WHERE 1 = 1"
        parameters = []
        if category and category != "All categories":
            query += " AND category = ?"
            parameters.append(category)
        if search.strip():
            term = f"%{search.strip()}%"
            query += (
                " AND (name LIKE ? OR part_number LIKE ? OR description LIKE ? "
                "OR applications LIKE ?)"
            )
            parameters.extend([term, term, term, term])
        query += " ORDER BY category, name"
        with self._connect() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]

    def get_component(self, component_id):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM components WHERE id = ?", (component_id,)
            ).fetchone()
        return dict(row) if row else None

    def component_categories(self):
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT DISTINCT category FROM components ORDER BY category"
            ).fetchall()
        return [row["category"] for row in rows]

    def component_count(self):
        with self._connect() as connection:
            return connection.execute("SELECT COUNT(*) FROM components").fetchone()[0]
