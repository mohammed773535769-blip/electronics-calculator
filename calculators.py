"""Calculation logic for the Electronics Calculator.

All calculator functions receive values in SI base units. The UI is
responsible for converting selected engineering units before calling them.
Keeping this file separate makes every formula easy to test.
"""

import math


class CalculatorError(ValueError):
    """A user-friendly input error."""


# Unit multipliers used by the interface.
UNIT_FACTORS = {
    "V": 1.0,
    "A": 1.0,
    "mA": 1e-3,
    "Ω": 1.0,
    "kΩ": 1e3,
    "MΩ": 1e6,
    "nF": 1e-9,
    "µF": 1e-6,
    "mF": 1e-3,
    "mH": 1e-3,
    "H": 1.0,
    "Hz": 1.0,
    "kHz": 1e3,
}


def parse_number(text, field_name):
    """Turn one text value into a finite float."""
    text = text.strip()
    if not text:
        raise CalculatorError(f"{field_name} is required.")

    try:
        value = float(text)
    except ValueError:
        raise CalculatorError(f"{field_name} must be a number.") from None

    if not math.isfinite(value):
        raise CalculatorError(f"{field_name} must be a finite number.")
    return value


def parse_number_list(text, field_name="Values"):
    """Read comma- or space-separated positive values."""
    parts = text.replace(",", " ").split()
    if not parts:
        raise CalculatorError(f"Enter at least two {field_name.lower()}.")

    values = []
    for part in parts:
        try:
            value = float(part)
        except ValueError:
            raise CalculatorError(f"'{part}' is not a valid number.") from None
        if not math.isfinite(value):
            raise CalculatorError(f"'{part}' is not a valid number.")
        if value <= 0:
            raise CalculatorError("Every value must be greater than zero.")
        values.append(value)

    return values


def to_base_unit(value, unit):
    """Convert a value to its SI base unit."""
    if unit not in UNIT_FACTORS:
        raise CalculatorError(f"Unsupported unit: {unit}")
    return value * UNIT_FACTORS[unit]


def format_engineering(value, unit, use_prefix=True):
    """Show a number with a convenient engineering prefix."""
    if not math.isfinite(value):
        return f"-- {unit}"

    if unit == "%":
        return f"{value:.2f} %"

    if not use_prefix:
        return f"{value:.4g} {unit}"

    if value == 0:
        return f"0 {unit}"

    prefixes = [
        (1e9, "G"),
        (1e6, "M"),
        (1e3, "k"),
        (1.0, ""),
        (1e-3, "m"),
        (1e-6, "µ"),
        (1e-9, "n"),
        (1e-12, "p"),
    ]
    size = abs(value)

    if size >= 1e12 or size < 1e-15:
        return f"{value:.3e} {unit}"

    for factor, prefix in prefixes:
        if size >= factor:
            scaled = value / factor
            return f"{scaled:.4g} {prefix}{unit}"

    return f"{value:.4g} {unit}"


def ohms_law(voltage=None, current=None, resistance=None, power=None):
    """Solve Ohm's law from any two supplied values."""
    values = [voltage, current, resistance, power]
    supplied = sum(value is not None for value in values)

    if supplied != 2:
        raise CalculatorError("Enter exactly two values and leave the other two blank.")
    if any(value is not None and value <= 0 for value in values):
        raise CalculatorError("All values must be greater than zero.")

    if voltage is not None and current is not None:
        resistance = voltage / current
        power = voltage * current
    elif voltage is not None and resistance is not None:
        current = voltage / resistance
        power = voltage * current
    elif voltage is not None and power is not None:
        current = power / voltage
        resistance = voltage / current
    elif current is not None and resistance is not None:
        voltage = current * resistance
        power = voltage * current
    elif current is not None and power is not None:
        voltage = power / current
        resistance = voltage / current
    else:  # resistance and power
        current = math.sqrt(power / resistance)
        voltage = current * resistance

    return {
        "voltage": voltage,
        "current": current,
        "resistance": resistance,
        "power": power,
    }


def combine_resistors(values):
    """Return the series and parallel equivalent resistance."""
    if len(values) < 2:
        raise CalculatorError("Enter at least two resistor values.")
    if any(value <= 0 for value in values):
        raise CalculatorError("Every resistance must be greater than zero.")

    series = sum(values)
    parallel = 1 / sum(1 / value for value in values)
    return {"series": series, "parallel": parallel}


def combine_capacitors(values):
    """Return the series and parallel equivalent capacitance."""
    if len(values) < 2:
        raise CalculatorError("Enter at least two capacitor values.")
    if any(value <= 0 for value in values):
        raise CalculatorError("Every capacitance must be greater than zero.")

    series = 1 / sum(1 / value for value in values)
    parallel = sum(values)
    return {"series": series, "parallel": parallel}


def impedance(resistance, inductance, capacitance, frequency):
    """Calculate inductive reactance, capacitive reactance and impedance."""
    if resistance < 0:
        raise CalculatorError("Resistance cannot be negative.")
    if inductance < 0:
        raise CalculatorError("Inductance cannot be negative.")
    if capacitance <= 0:
        raise CalculatorError("Capacitance must be greater than zero.")
    if frequency <= 0:
        raise CalculatorError("Frequency must be greater than zero.")

    inductive_reactance = 2 * math.pi * frequency * inductance
    capacitive_reactance = 1 / (2 * math.pi * frequency * capacitance)
    total = math.sqrt(
        resistance**2 + (inductive_reactance - capacitive_reactance) ** 2
    )

    return {
        "xl": inductive_reactance,
        "xc": capacitive_reactance,
        "z": total,
    }


def voltage_divider(input_voltage, r1, r2):
    """Calculate output voltage when both divider resistors are known."""
    if input_voltage <= 0:
        raise CalculatorError("Input voltage must be greater than zero.")
    if r1 <= 0 or r2 <= 0:
        raise CalculatorError("Both resistors must be greater than zero.")

    output_voltage = input_voltage * r2 / (r1 + r2)
    return output_voltage


def voltage_divider_for_r2(input_voltage, r1, output_voltage):
    """Calculate the lower resistor needed for a target output voltage."""
    if input_voltage <= 0:
        raise CalculatorError("Input voltage must be greater than zero.")
    if r1 <= 0:
        raise CalculatorError("R1 must be greater than zero.")
    if not 0 < output_voltage < input_voltage:
        raise CalculatorError("Desired output must be between 0 V and the input voltage.")

    return output_voltage * r1 / (input_voltage - output_voltage)


def current_divider(total_current, r1, r2):
    """Calculate the current through each parallel resistor."""
    if total_current < 0:
        raise CalculatorError("Total current cannot be negative.")
    if r1 <= 0 or r2 <= 0:
        raise CalculatorError("Both resistors must be greater than zero.")

    current_1 = total_current * r2 / (r1 + r2)
    current_2 = total_current * r1 / (r1 + r2)
    return {"i1": current_1, "i2": current_2, "total": current_1 + current_2}


def led_resistor(supply_voltage, forward_voltage, current):
    """Calculate the series resistor, resistor power and a safe rating."""
    if forward_voltage < 0:
        raise CalculatorError("LED forward voltage cannot be negative.")
    if supply_voltage <= forward_voltage:
        raise CalculatorError("Supply voltage must be greater than LED forward voltage.")
    if current <= 0:
        raise CalculatorError("LED current must be greater than zero.")

    resistance = (supply_voltage - forward_voltage) / current
    power = current**2 * resistance
    return {
        "resistance": resistance,
        "power": power,
        "recommended_power": 2 * power,
    }


BAND_COLORS = {
    "Black": 0,
    "Brown": 1,
    "Red": 2,
    "Orange": 3,
    "Yellow": 4,
    "Green": 5,
    "Blue": 6,
    "Violet": 7,
    "Grey": 8,
    "White": 9,
}

MULTIPLIER_COLORS = {
    "Black": 1,
    "Brown": 10,
    "Red": 100,
    "Orange": 1_000,
    "Yellow": 10_000,
    "Green": 100_000,
    "Blue": 1_000_000,
    "Violet": 10_000_000,
    "Grey": 100_000_000,
    "White": 1_000_000_000,
    "Gold": 0.1,
    "Silver": 0.01,
}


def resistor_color_code(first, second, multiplier):
    """Decode a three-band resistor colour code."""
    if first not in BAND_COLORS:
        raise CalculatorError("Choose a valid first-band colour.")
    if second not in BAND_COLORS:
        raise CalculatorError("Choose a valid second-band colour.")
    if multiplier not in MULTIPLIER_COLORS:
        raise CalculatorError("Choose a valid multiplier-band colour.")

    resistance = (BAND_COLORS[first] * 10 + BAND_COLORS[second]) * MULTIPLIER_COLORS[multiplier]
    return resistance


def timer_555(r1, r2, capacitance):
    """Calculate 555 astable timing values."""
    if r1 <= 0 or r2 <= 0 or capacitance <= 0:
        raise CalculatorError("R1, R2 and capacitance must all be greater than zero.")

    on_time = 0.693 * (r1 + r2) * capacitance
    off_time = 0.693 * r2 * capacitance
    period = on_time + off_time
    frequency = 1 / period
    duty_cycle = on_time / period * 100

    return {
        "on_time": on_time,
        "off_time": off_time,
        "frequency": frequency,
        "duty_cycle": duty_cycle,
    }
