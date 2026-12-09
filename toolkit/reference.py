"""Offline engineering reference data.

The tables here are deliberately generic. Component ratings and pinouts are
not included unless a specific datasheet is available; the UI therefore tells
users to verify the manufacturer datasheet before designing hardware.
"""

from toolkit.units import E_SERIES


REFERENCE_TOPICS = [
    {
        "key": "formulas",
        "title": "Common Formulas",
        "description": "Core electrical and electronics equations used by the toolkit.",
        "keywords": ("formula", "equation", "ohms law", "power", "reactance"),
    },
    {
        "key": "si_prefixes",
        "title": "SI Prefixes",
        "description": "Metric prefixes used for component values and measurements.",
        "keywords": ("si", "prefix", "micro", "nano", "kilo", "mega"),
    },
    {
        "key": "symbols",
        "title": "Electrical Symbols",
        "description": "Common schematic symbols and their meanings.",
        "keywords": ("symbol", "schematic", "resistor", "capacitor", "ground"),
    },
    {
        "key": "resistor_values",
        "title": "Standard Resistor Values",
        "description": "E6, E12, and E24 preferred values per decade.",
        "keywords": ("resistor", "e6", "e12", "e24", "standard", "values"),
    },
    {
        "key": "capacitor_values",
        "title": "Common Capacitor Values",
        "description": "Common three-digit capacitor codes and decoded values.",
        "keywords": ("capacitor", "code", "104", "103", "ceramic"),
    },
    {
        "key": "transistor_pinouts",
        "title": "Transistor Pinout Reference",
        "description": "Package-level guidance without inventing part-specific pin numbers.",
        "keywords": ("transistor", "bjt", "mosfet", "pinout", "to-92", "to-220"),
    },
    {
        "key": "diode_reference",
        "title": "Diode Reference",
        "description": "Diode families and typical application areas.",
        "keywords": ("diode", "rectifier", "schottky", "zener", "led"),
    },
    {
        "key": "ic74",
        "title": "74-Series IC Reference",
        "description": "Common 74HC logic functions. Verify package and pinout in a datasheet.",
        "keywords": ("74hc", "logic ic", "nand", "nor", "shift register"),
    },
    {
        "key": "logic_tables",
        "title": "Logic Gate Truth Tables",
        "description": "Truth tables for standard two-input gates and the inverter.",
        "keywords": ("logic", "and", "or", "nand", "nor", "xor", "truth table"),
    },
    {
        "key": "uart",
        "title": "UART Configuration Reference",
        "description": "Common frame settings and baud-rate concepts for serial links.",
        "keywords": ("uart", "serial", "baud", "parity", "stop bit"),
    },
    {
        "key": "i2c",
        "title": "I2C Address Reference",
        "description": "Seven-bit addressing, reserved ranges, and read/write bytes.",
        "keywords": ("i2c", "address", "7-bit", "read", "write"),
    },
    {
        "key": "unit_conversions",
        "title": "Engineering Unit Conversions",
        "description": "Selected conversion examples and the interactive unit converter.",
        "keywords": ("unit", "conversion", "si", "length", "mass", "energy"),
    },
]

REFERENCE_BY_KEY = {topic["key"]: topic for topic in REFERENCE_TOPICS}


SI_PREFIXES = [
    ("tera", "T", 1e12, "1 THz = 1 000 000 000 000 Hz"),
    ("giga", "G", 1e9, "1 GHz = 1 000 000 000 Hz"),
    ("mega", "M", 1e6, "1 MΩ = 1 000 000 Ω"),
    ("kilo", "k", 1e3, "1 kΩ = 1 000 Ω"),
    ("unit", "", 1.0, "1 V = 1 V"),
    ("milli", "m", 1e-3, "1 mA = 0.001 A"),
    ("micro", "µ", 1e-6, "1 µF = 0.000001 F"),
    ("nano", "n", 1e-9, "1 nF = 0.000000001 F"),
    ("pico", "p", 1e-12, "1 pF = 0.000000000001 F"),
    ("femto", "f", 1e-15, "1 fF = 1e-15 F"),
]

ELECTRICAL_SYMBOLS = [
    ("Ω", "Ohm", "Resistance; also written as R."),
    ("V", "Volt", "Electrical potential difference."),
    ("A", "Ampere", "Electric current."),
    ("W", "Watt", "Real power."),
    ("F", "Farad", "Capacitance."),
    ("H", "Henry", "Inductance."),
    ("Hz", "Hertz", "Cycles per second."),
    ("⏚", "Ground", "0 V reference node; chassis or earth variants exist."),
    ("→", "Current direction", "Conventional current flows positive to negative."),
    ("+", "Polarity", "Positive terminal or non-inverting input."),
    ("−", "Polarity", "Negative terminal or inverting input."),
    ("∼", "AC source", "Time-varying voltage or current source."),
]

COMMON_FORMULAS = {
    "DC and Ohm's law": [
        ("V = I × R", "Voltage from current and resistance."),
        ("I = V / R", "Current from voltage and resistance."),
        ("P = V × I", "Real power in a DC or resistive circuit."),
        ("P = I² × R = V² / R", "Power in a resistor."),
    ],
    "AC reactance and impedance": [
        ("X_L = 2πfL", "Inductive reactance in ohms."),
        ("X_C = 1 / (2πfC)", "Capacitive reactance in ohms."),
        ("Z = √(R² + (X_L − X_C)²)", "Series RLC impedance magnitude."),
        ("f₀ = 1 / (2π√(LC))", "Series RLC resonant frequency."),
        ("Q = (1/R) × √(L/C)", "Series RLC quality factor."),
    ],
    "RC and RL time constants": [
        ("τ = R × C", "RC time constant in seconds."),
        ("τ = L / R", "RL time constant in seconds."),
        ("f_c = 1 / (2πRC)", "First-order RC cutoff frequency."),
        ("t_settle ≈ 5τ", "Approximate 99.3% settling time."),
    ],
    "Dividers and sources": [
        ("V_out = V_in × R2 / (R1 + R2)", "Unloaded resistive voltage divider."),
        ("I1 = I_total × R2 / (R1 + R2)", "Current divider branch current."),
        ("V_Th = V_oc", "Thevenin voltage equals open-circuit voltage."),
        ("R_Th = V_oc / I_sc", "Thevenin resistance from open/short measurements."),
    ],
    "Semiconductors": [
        ("R = (V_supply − V_forward) / I", "Series resistor for a diode or LED."),
        ("I_B = I_C / hFE × overdrive", "Base current estimate for a BJT switch."),
        ("P_reg = (V_in − V_out) × I_load", "Linear regulator dissipation."),
        ("η = V_out / V_in × 100%", "Ideal linear regulator efficiency."),
    ],
    "Embedded systems": [
        ("LSB = V_REF / 2^N", "ADC or DAC step size."),
        ("V_out = V_REF × code / 2^N", "DAC output voltage."),
        ("f_PWM = f_clock / (prescaler × period)", "Timer PWM frequency."),
        ("Divider = f_clock / (oversampling × baud)", "Generic UART divider."),
    ],
}


TRANSISTOR_PINOUTS = [
    ("TO-92", "BJT: base, collector, emitter (order varies); MOSFET: gate, drain, source (order varies)",
     "Pin order changes between part numbers and manufacturers. Verify the exact datasheet."),
    ("TO-220", "BJT: base, collector, emitter; MOSFET: gate, drain, source",
     "The metal tab is often connected internally to the collector or drain. Verify before mounting."),
    ("TO-247 / TO-3P", "Power BJT or MOSFET: base/gate, collector/drain, emitter/source",
     "Package drawing and tab connection are part-specific. Check the datasheet."),
    ("SOT-23", "Small BJT or MOSFET: three terminals",
     "Pin numbering is not consistent across parts. Verify the exact suffix and datasheet."),
    ("SOT-223", "Small power transistor or regulator",
     "The tab is often an electrical terminal. Verify copper area and pinout."),
    ("D2PAK / TO-263", "Surface-mount power transistor",
     "Tab connection, pin numbering, and thermal pad requirements are part-specific."),
]

DIODE_REFERENCES = [
    ("Rectifier diode", "AC rectification, reverse-polarity protection",
     "Forward drop is roughly 0.6–0.8 V for silicon, but the exact value depends on current."),
    ("Schottky diode", "Low-voltage rectification, ORing, fast switching",
     "Lower forward drop and fast recovery; reverse leakage can be higher."),
    ("Zener diode", "Shunt regulation, clamping, voltage reference",
     "Operates in reverse breakdown. The test current and tolerance matter."),
    ("LED", "Indicators, illumination, optoelectronics",
     "Forward voltage depends on color and chemistry. Always use a current-limiting element."),
    ("TVS diode", "Transient and ESD protection",
     "Choose standoff voltage, clamping voltage, and surge rating from the datasheet."),
    ("Photodiode", "Light detection and optical receivers",
     "Can be operated in photovoltaic or photoconductive mode."),
]

IC_74_SERIES = [
    ("74HC00", "Quad 2-input NAND", "Four independent NAND gates."),
    ("74HC02", "Quad 2-input NOR", "Four independent NOR gates."),
    ("74HC04", "Hex inverter", "Six independent inverters."),
    ("74HC08", "Quad 2-input AND", "Four independent AND gates."),
    ("74HC32", "Quad 2-input OR", "Four independent OR gates."),
    ("74HC86", "Quad 2-input XOR", "Four independent XOR gates."),
    ("74HC138", "3-to-8 line decoder/demultiplexer", "Selects one of eight outputs from a 3-bit address."),
    ("74HC595", "8-bit serial-in/parallel-out shift register", "Includes an output latch; often used to expand outputs."),
]

LOGIC_GATES = {
    "AND": [(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1)],
    "OR": [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)],
    "NAND": [(0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, 0)],
    "NOR": [(0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 0)],
    "XOR": [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)],
    "XNOR": [(0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 1)],
    "NOT A": [(0, 0, 1), (1, 0, 0)],
}

UART_BAUD_RATES = [
    ("300", "Very low-speed legacy links"),
    ("1200", "Legacy serial equipment"),
    ("2400", "Legacy serial equipment"),
    ("4800", "Slow sensors and legacy devices"),
    ("9600", "Common default for many modules"),
    ("19200", "General-purpose serial links"),
    ("38400", "Faster serial links"),
    ("57600", "Common module and debug rate"),
    ("115200", "Common debug and module rate"),
    ("230400", "High-speed serial links"),
    ("460800", "High-speed serial links"),
    ("921600", "High-speed links; check clock error"),
]

UART_FRAME_REFERENCE = [
    ("Data bits", "5, 6, 7, 8, or 9", "8 is the most common choice for byte-oriented data."),
    ("Parity", "None, even, odd, mark, space", "Even/odd parity adds one bit; none is common when the link is reliable."),
    ("Stop bits", "1, 1.5, or 2", "1 is common. 1.5 is mainly a legacy option."),
    ("Flow control", "None, RTS/CTS, XON/XOFF", "Hardware flow control uses extra pins; verify both ends support it."),
    ("Logic levels", "TTL/CMOS, RS-232, RS-485", "Never connect RS-232 voltage levels directly to a microcontroller UART."),
]

I2C_RESERVED_RANGES = [
    ("0x00–0x07", "Reserved", "Avoid these addresses for ordinary devices."),
    ("0x08–0x77", "General 7-bit range", "Usable by many devices, subject to the specific device datasheet."),
    ("0x78–0x7F", "Reserved", "10-bit addressing and reserved functions use this range."),
]

UNIT_CONVERSION_EXAMPLES = [
    ("1 kΩ", "1 000 Ω", "Resistance"),
    ("1 MΩ", "1 000 000 Ω", "Resistance"),
    ("1 µF", "1 000 nF", "Capacitance"),
    ("1 nF", "1 000 pF", "Capacitance"),
    ("1 mH", "0.001 H", "Inductance"),
    ("1 MHz", "1 000 kHz", "Frequency"),
    ("1 ms", "1 000 µs", "Time"),
    ("1 Ah", "1 000 mAh", "Battery capacity"),
    ("1 in", "25.4 mm", "Length"),
    ("1 lb", "0.45359237 kg", "Mass"),
    ("1 kWh", "3 600 000 J", "Energy"),
]


def _table(heading, columns, rows, note=""):
    return {
        "type": "table",
        "heading": heading,
        "columns": list(columns),
        "rows": [list(row) for row in rows],
        "note": note,
    }


def _text(heading, body):
    return {"type": "text", "heading": heading, "body": body}


def reference_sections(key):
    """Return display sections for a reference topic."""
    if key == "formulas":
        sections = []
        for category, rows in COMMON_FORMULAS.items():
            sections.append(_table(category, ("Formula", "Use"), rows))
        sections.append(
            _text(
                "Assumptions",
                "These equations assume ideal components unless stated otherwise. "
                "Real components have tolerance, parasitic resistance, and temperature effects.",
            )
        )
        return sections

    if key == "si_prefixes":
        return [
            _table(
                "Metric prefixes",
                ("Prefix", "Symbol", "Factor", "Example"),
                SI_PREFIXES,
            ),
            _text(
                "Tip",
                "Engineering notation groups values in powers of 1000. The calculator "
                "results use prefixes such as kΩ, mA, µF, and nF automatically.",
            ),
        ]

    if key == "symbols":
        return [
            _table(
                "Schematic symbols",
                ("Symbol", "Name", "Meaning"),
                ELECTRICAL_SYMBOLS,
            ),
            _text(
                "Note",
                "Schematic symbol styles vary between standards and CAD tools. The meaning "
                "above is the common engineering interpretation.",
            ),
        ]

    if key == "resistor_values":
        rows = [(series, ", ".join(str(value) for value in values)) for series, values in E_SERIES.items()]
        return [
            _table(
                "Preferred values per decade",
                ("Series", "Base values"),
                rows,
                "Multiply each value by a power of ten. E24 is a good default for general work.",
            ),
            _text(
                "Why preferred values exist",
                "Preferred values keep tolerances from overlapping too much and make parts easier to source. "
                "A calculated resistor may need to be rounded to the nearest standard value.",
            ),
        ]

    if key == "capacitor_values":
        rows = [
            ("100", "10 pF", "Ceramic / small-value code"),
            ("101", "100 pF", "Ceramic / small-value code"),
            ("102", "1 nF", "Common ceramic value"),
            ("103", "10 nF", "Common ceramic value"),
            ("104", "100 nF", "Very common decoupling capacitor"),
            ("105", "1 µF", "Common ceramic value"),
            ("223", "22 nF", "Common film/ceramic value"),
            ("473", "47 nF", "Common film/ceramic value"),
            ("474", "470 nF", "Common film value"),
            ("475", "4.7 µF", "Often electrolytic or large ceramic"),
        ]
        return [
            _table(
                "Three-digit capacitor codes",
                ("Code", "Capacitance", "Typical use"),
                rows,
                "The first two digits are significant; the third digit is the number of zeros, in picofarads.",
            ),
            _text(
                "Tolerance letters",
                "Common tolerance letters include J (±5%), K (±10%), and M (±20%). "
                "Small-value ceramics may use B/C/D (±0.1/0.25/0.5 pF). Always check the part datasheet.",
            ),
        ]

    if key == "transistor_pinouts":
        return [
            _table(
                "Package-level guidance",
                ("Package", "Typical terminals", "Verification note"),
                TRANSISTOR_PINOUTS,
                "Pin numbers and lead order are deliberately not invented here. Confirm the exact part number and package.",
            )
        ]

    if key == "diode_reference":
        return [
            _table(
                "Diode families",
                ("Family", "Typical use", "Engineering note"),
                DIODE_REFERENCES,
            ),
            _text(
                "Important",
                "Forward voltage and current ratings are part-specific. Use the manufacturer datasheet, "
                "not a generic family description, for a real design.",
            ),
        ]

    if key == "ic74":
        return [
            _table(
                "Common 74HC functions",
                ("Part", "Function", "Note"),
                IC_74_SERIES,
                "Function summaries only. Confirm logic family, supply voltage, package, and pinout in the datasheet.",
            )
        ]

    if key == "logic_tables":
        sections = []
        for gate, rows in LOGIC_GATES.items():
            if gate == "NOT A":
                sections.append(
                    _table("NOT A (inverter)", ("A", "Y"), [(row[0], row[2]) for row in rows])
                )
            else:
                sections.append(_table(f"{gate} gate", ("A", "B", "Y"), rows))
        return sections

    if key == "uart":
        return [
            _table(
                "Common baud rates",
                ("Baud", "Typical use"),
                UART_BAUD_RATES,
                "Baud rate is symbols per second. For a simple UART frame, one symbol equals one bit.",
            ),
            _table(
                "Frame settings",
                ("Setting", "Common choices", "Engineering note"),
                UART_FRAME_REFERENCE,
            ),
            _text(
                "Clock accuracy",
                "Both ends must agree on baud rate and frame format. A generic divider is only an estimate: "
                "the exact register value and error budget depend on the microcontroller reference manual.",
            ),
        ]

    if key == "i2c":
        return [
            _table(
                "Seven-bit address ranges",
                ("Range", "Status", "Note"),
                I2C_RESERVED_RANGES,
            ),
            _text(
                "Read/write byte",
                "A seven-bit address is shifted left by one bit for the bus byte. The least-significant "
                "bit is 0 for write and 1 for read. Example: 0x3C becomes 0x78 for write and 0x79 for read.",
            ),
            _text(
                "Note",
                "Some vendors quote an eight-bit address that already includes the read/write bit. "
                "Check whether the datasheet uses seven-bit or eight-bit notation.",
            ),
        ]

    if key == "unit_conversions":
        return [
            _table(
                "Selected conversions",
                ("From", "To", "Quantity"),
                UNIT_CONVERSION_EXAMPLES,
            ),
            _text(
                "Use the Unit Converter",
                "The Circuit Basics category includes an interactive converter for voltage, current, "
                "resistance, capacitance, inductance, frequency, time, power, charge, area, length, mass, and energy.",
            ),
        ]

    return [_text("Reference unavailable", "This reference topic has not been implemented.")]


__all__ = [
    "REFERENCE_TOPICS",
    "REFERENCE_BY_KEY",
    "reference_sections",
    "SI_PREFIXES",
    "ELECTRICAL_SYMBOLS",
    "COMMON_FORMULAS",
    "TRANSISTOR_PINOUTS",
    "DIODE_REFERENCES",
    "IC_74_SERIES",
    "LOGIC_GATES",
    "UART_BAUD_RATES",
    "UART_FRAME_REFERENCE",
    "I2C_RESERVED_RANGES",
    "UNIT_CONVERSION_EXAMPLES",
]
