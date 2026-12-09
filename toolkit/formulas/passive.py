"""Passive component and general electrical formulas."""

import math

from calculators import BAND_COLORS, MULTIPLIER_COLORS, CalculatorError


TOLERANCE_COLORS = {
    "Brown": 1.0,
    "Red": 2.0,
    "Green": 0.5,
    "Blue": 0.25,
    "Violet": 0.1,
    "Grey": 0.05,
    "Gold": 5.0,
    "Silver": 10.0,
}

TEMPERATURE_COLORS = {
    "Black": 250,
    "Brown": 100,
    "Red": 50,
    "Orange": 15,
    "Yellow": 25,
    "Green": 20,
    "Blue": 10,
    "Violet": 5,
    "Grey": 1,
}

CAPACITOR_TOLERANCES = {
    "B": "±0.1 pF",
    "C": "±0.25 pF",
    "D": "±0.5 pF",
    "F": "±1%",
    "G": "±2%",
    "J": "±5%",
    "K": "±10%",
    "M": "±20%",
    "P": "+100% / -0%",
    "Z": "+80% / -20%",
}


def _positive(value, label):
    if value <= 0:
        raise CalculatorError(f"{label} must be greater than zero.")


def rc_time_constant(resistance, capacitance):
    """Return RC time constant, cutoff frequency, and 5-tau settling time."""
    _positive(resistance, "Resistance")
    _positive(capacitance, "Capacitance")
    tau = resistance * capacitance
    return {
        "tau": tau,
        "cutoff": 1 / (2 * math.pi * resistance * capacitance),
        "settle": 5 * tau,
    }


def rl_time_constant(resistance, inductance):
    """Return RL time constant, cutoff frequency, and 5-tau settling time."""
    _positive(resistance, "Resistance")
    _positive(inductance, "Inductance")
    tau = inductance / resistance
    return {
        "tau": tau,
        "cutoff": resistance / (2 * math.pi * inductance),
        "settle": 5 * tau,
    }


def rlc_resonance(inductance, capacitance, resistance):
    """Return series RLC resonant frequency, Q, and bandwidth."""
    _positive(inductance, "Inductance")
    _positive(capacitance, "Capacitance")
    _positive(resistance, "Resistance")
    frequency = 1 / (2 * math.pi * math.sqrt(inductance * capacitance))
    reactance = 2 * math.pi * frequency * inductance
    quality = (1 / resistance) * math.sqrt(inductance / capacitance)
    return {
        "frequency": frequency,
        "reactance": reactance,
        "quality": quality,
        "bandwidth": frequency / quality,
    }


def network_equivalent(values, component_type):
    """Calculate series and parallel equivalents for R, L, or C networks."""
    if len(values) < 2:
        raise CalculatorError("Enter at least two component values.")
    if any(value <= 0 for value in values):
        raise CalculatorError("Every component value must be greater than zero.")

    if component_type == "Capacitors":
        series = 1 / sum(1 / value for value in values)
        parallel = sum(values)
    elif component_type in ("Resistors", "Inductors"):
        series = sum(values)
        parallel = 1 / sum(1 / value for value in values)
    else:
        raise CalculatorError("Choose a supported component type.")
    return {"series": series, "parallel": parallel}


def decode_capacitor_code(code):
    """Decode a standard three-digit capacitor code."""
    cleaned = code.strip().upper()
    tolerance = None
    if cleaned and cleaned[-1].isalpha():
        tolerance = cleaned[-1]
        cleaned = cleaned[:-1]
    if len(cleaned) != 3 or not cleaned.isdigit():
        raise CalculatorError("Capacitor code must be three digits, optionally followed by a tolerance letter.")

    value_pf = int(cleaned[:2]) * 10 ** int(cleaned[2])
    if tolerance and tolerance not in CAPACITOR_TOLERANCES:
        raise CalculatorError("Unknown capacitor tolerance letter.")
    return {
        "picofarads": value_pf,
        "nanofarads": value_pf / 1e3,
        "microfarads": value_pf / 1e6,
        "tolerance": CAPACITOR_TOLERANCES.get(tolerance),
        "tolerance_letter": tolerance,
    }


def capacitive_reactance(frequency, capacitance):
    """Calculate capacitive reactance."""
    _positive(frequency, "Frequency")
    _positive(capacitance, "Capacitance")
    return 1 / (2 * math.pi * frequency * capacitance)


def inductive_reactance(frequency, inductance):
    """Calculate inductive reactance."""
    _positive(frequency, "Frequency")
    _positive(inductance, "Inductance")
    return 2 * math.pi * frequency * inductance


def frequency_period(value, mode):
    """Convert between frequency and period."""
    _positive(value, "Input value")
    if mode == "Frequency to period":
        return {"frequency": value, "period": 1 / value}
    if mode == "Period to frequency":
        return {"frequency": 1 / value, "period": value}
    raise CalculatorError("Choose a valid conversion mode.")


def power_calculator(mode, voltage, current, power_factor=1.0):
    """Calculate DC or single-phase AC power values."""
    _positive(voltage, "Voltage")
    _positive(current, "Current")

    if mode == "DC":
        real = voltage * current
        apparent = real
        reactive = 0.0
        factor = 1.0
    elif mode == "AC single phase":
        if not 0 <= power_factor <= 1:
            raise CalculatorError("Power factor must be between 0 and 1.")
        apparent = voltage * current
        real = apparent * power_factor
        reactive = math.sqrt(max(0.0, apparent**2 - real**2))
        factor = power_factor
    else:
        raise CalculatorError("Choose DC or AC single phase.")

    return {
        "real": real,
        "apparent": apparent,
        "reactive": reactive,
        "power_factor": factor,
    }


def decibel_calculator(mode, first, second=None):
    """Convert ratios, power, and dBm values."""
    if mode in ("Power ratio to dB", "Voltage ratio to dB"):
        _positive(first, "Reference value")
        if second is None:
            raise CalculatorError("Enter both ratio values.")
        _positive(second, "Measured value")
        if mode == "Power ratio to dB":
            return {"db": 10 * math.log10(second / first)}
        return {"db": 20 * math.log10(second / first)}

    if mode == "Power (W) to dBm":
        _positive(first, "Power")
        return {"dbm": 10 * math.log10(first / 1e-3), "power": first}

    if mode == "dBm to power (W)":
        return {"dbm": first, "power": 1e-3 * 10 ** (first / 10)}

    raise CalculatorError("Choose a valid decibel conversion.")


def resistor_bands_decode(colors):
    """Decode 3-, 4-, 5-, or 6-band resistor colors."""
    band_count = len(colors)
    if band_count not in (3, 4, 5, 6):
        raise CalculatorError("Choose between 3 and 6 bands.")

    digit_count = 2 if band_count in (3, 4) else 3
    digit_colors = colors[:digit_count]
    multiplier_color = colors[digit_count]

    if any(color not in BAND_COLORS for color in digit_colors):
        raise CalculatorError("Choose valid digit-band colors.")
    if multiplier_color not in MULTIPLIER_COLORS:
        raise CalculatorError("Choose a valid multiplier-band color.")

    digit_text = "".join(str(BAND_COLORS[color]) for color in digit_colors)
    resistance = int(digit_text) * MULTIPLIER_COLORS[multiplier_color]

    tolerance = None
    temperature = None
    if band_count >= 4:
        tolerance_color = colors[digit_count + 1]
        if tolerance_color not in TOLERANCE_COLORS:
            raise CalculatorError("Choose a valid tolerance-band color.")
        tolerance = TOLERANCE_COLORS[tolerance_color]
    if band_count == 6:
        temperature_color = colors[5]
        if temperature_color not in TEMPERATURE_COLORS:
            raise CalculatorError("Choose a valid temperature-coefficient color.")
        temperature = TEMPERATURE_COLORS[temperature_color]

    return {
        "resistance": resistance,
        "digits": digit_text,
        "multiplier": MULTIPLIER_COLORS[multiplier_color],
        "tolerance": tolerance,
        "temperature": temperature,
    }
