"""Unit conversion, parsing, formatting, and standard-value helpers."""

import math

from calculators import CalculatorError, format_engineering


UNIT_FACTORS = {
    "V": 1.0,
    "mV": 1e-3,
    "kV": 1e3,
    "A": 1.0,
    "mA": 1e-3,
    "µA": 1e-6,
    "Ω": 1.0,
    "mΩ": 1e-3,
    "kΩ": 1e3,
    "MΩ": 1e6,
    "F": 1.0,
    "mF": 1e-3,
    "µF": 1e-6,
    "nF": 1e-9,
    "pF": 1e-12,
    "H": 1.0,
    "mH": 1e-3,
    "µH": 1e-6,
    "Hz": 1.0,
    "kHz": 1e3,
    "MHz": 1e6,
    "GHz": 1e9,
    "s": 1.0,
    "ms": 1e-3,
    "µs": 1e-6,
    "ns": 1e-9,
    "W": 1.0,
    "mW": 1e-3,
    "kW": 1e3,
    "mAh": 1e-3,
    "Ah": 1.0,
    "mm²": 1e-6,
    "cm²": 1e-4,
    "m²": 1.0,
    "mm": 1e-3,
    "cm": 1e-2,
    "m": 1.0,
    "g": 1e-3,
    "kg": 1.0,
    "lb": 0.45359237,
    "J": 1.0,
    "Wh": 3600.0,
    "kWh": 3.6e6,
}


UNIT_GROUPS = {
    "Voltage": ["V", "mV", "kV"],
    "Current": ["A", "mA", "µA"],
    "Resistance": ["Ω", "mΩ", "kΩ", "MΩ"],
    "Capacitance": ["F", "mF", "µF", "nF", "pF"],
    "Inductance": ["H", "mH", "µH"],
    "Frequency": ["Hz", "kHz", "MHz", "GHz"],
    "Time": ["s", "ms", "µs", "ns"],
    "Power": ["W", "mW", "kW"],
    "Charge": ["Ah", "mAh"],
    "Area": ["mm²", "cm²", "m²"],
    "Length": ["mm", "cm", "m"],
    "Mass": ["g", "kg", "lb"],
    "Energy": ["J", "Wh", "kWh"],
}


def unit_group(unit):
    """Return the measurement group that contains a unit."""
    for name, units in UNIT_GROUPS.items():
        if unit in units:
            return name
    raise CalculatorError(f"Unsupported unit: {unit}")


def convert_unit(value, from_unit, to_unit):
    """Convert a value between units of the same measurement group."""
    group_from = unit_group(from_unit)
    group_to = unit_group(to_unit)
    if group_from != group_to:
        raise CalculatorError("Choose two units from the same measurement group.")
    base_value = value * unit_factor(from_unit)
    result = base_value / unit_factor(to_unit)
    return {
        "group": group_from,
        "base": base_value,
        "result": result,
    }


def unit_factor(unit):
    """Return the SI multiplier for a supported unit."""
    if unit not in UNIT_FACTORS:
        raise CalculatorError(f"Unsupported unit: {unit}")
    return UNIT_FACTORS[unit]


def to_base(value, unit):
    """Convert a display value into its SI base unit."""
    return value * unit_factor(unit)


def parse_float(text, label, allow_negative=False, allow_zero=True):
    """Parse one finite number with optional sign and zero checks."""
    text = text.strip()
    if not text:
        raise CalculatorError(f"{label} is required.")
    try:
        value = float(text)
    except ValueError:
        raise CalculatorError(f"{label} must be a number.") from None
    if not math.isfinite(value):
        raise CalculatorError(f"{label} must be finite.")
    if not allow_negative and value < 0:
        raise CalculatorError(f"{label} cannot be negative.")
    if not allow_zero and value == 0:
        raise CalculatorError(f"{label} must be greater than zero.")
    return value


def parse_optional_float(text, label, allow_negative=False):
    """Return None for an empty optional field."""
    if not text.strip():
        return None
    return parse_float(text, label, allow_negative=allow_negative)


def parse_int(text, label, minimum=None, maximum=None):
    """Parse an integer and optionally enforce a range."""
    text = text.strip()
    if not text:
        raise CalculatorError(f"{label} is required.")
    try:
        value = int(text, 0)
    except ValueError:
        raise CalculatorError(f"{label} must be a whole number.") from None
    if minimum is not None and value < minimum:
        raise CalculatorError(f"{label} must be at least {minimum}.")
    if maximum is not None and value > maximum:
        raise CalculatorError(f"{label} must be at most {maximum}.")
    return value


def parse_list(text, label, allow_negative=False):
    """Parse comma- or space-separated numbers."""
    parts = text.replace(",", " ").split()
    if not parts:
        raise CalculatorError(f"Enter at least one {label.lower()} value.")
    values = []
    for part in parts:
        values.append(
            parse_float(
                part,
                f"Value '{part}'",
                allow_negative=allow_negative,
                allow_zero=allow_negative,
            )
        )
    return values


def format_number(value, decimals=4):
    """Format a dimensionless value without an engineering prefix."""
    if not math.isfinite(value):
        return "--"
    return f"{value:.{decimals}g}"


def format_fixed(value, unit, decimals=3):
    """Format a value with a fixed decimal count and unit."""
    return f"{value:.{decimals}f} {unit}"


def format_db(value, unit="dB"):
    """Format decibel values without SI prefixes."""
    return f"{value:.3f} {unit}"


E_SERIES = {
    "E6": [10, 15, 22, 33, 47, 68],
    "E12": [10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82],
    "E24": [
        10, 11, 12, 13, 15, 16, 18, 20, 22, 24, 27, 30,
        33, 36, 39, 43, 47, 51, 56, 62, 68, 75, 82, 91,
    ],
}


def standard_series(series="E12"):
    """Return all standard values across the usual decade range."""
    base_values = E_SERIES[series]
    values = []
    for multiplier in (0.01, 0.1, 1, 10, 100, 1000, 10000, 100000):
        values.extend(value * multiplier for value in base_values)
    return sorted(values)


def nearest_standard_resistance(value, series="E12", direction="up"):
    """Choose the nearest E-series resistor at or above/below a target."""
    values = standard_series(series)
    if direction == "up":
        for candidate in values:
            if candidate >= value:
                return candidate
        return max(values)
    for candidate in reversed(values):
        if candidate <= value:
            return candidate
    return min(values)


STANDARD_WIRE_AREAS = [
    0.5, 0.75, 1.0, 1.5, 2.5, 4.0, 6.0, 10.0, 16.0, 25.0,
    35.0, 50.0, 70.0, 95.0, 120.0, 150.0, 185.0, 240.0,
]


def next_standard_wire_area(area):
    """Return the smallest listed metric area at or above the requirement."""
    for candidate in STANDARD_WIRE_AREAS:
        if candidate >= area:
            return candidate
    return None


__all__ = [
    "CalculatorError",
    "UNIT_FACTORS",
    "E_SERIES",
    "format_db",
    "format_engineering",
    "format_fixed",
    "format_number",
    "nearest_standard_resistance",
    "next_standard_wire_area",
    "parse_float",
    "parse_int",
    "parse_list",
    "parse_optional_float",
    "standard_series",
    "to_base",
    "unit_factor",
    "UNIT_GROUPS",
    "unit_group",
    "convert_unit",
]
