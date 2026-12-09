"""Ideal operational-amplifier formulas."""

import math

from calculators import CalculatorError


def _positive(value, label):
    if value <= 0:
        raise CalculatorError(f"{label} must be greater than zero.")


def inverting_amplifier(input_voltage, input_resistor, feedback_resistor):
    """Calculate ideal inverting amplifier gain and output."""
    _positive(input_resistor, "Input resistor")
    _positive(feedback_resistor, "Feedback resistor")
    gain = -feedback_resistor / input_resistor
    return {"gain": gain, "output": input_voltage * gain}


def non_inverting_amplifier(input_voltage, input_resistor, feedback_resistor):
    """Calculate ideal non-inverting amplifier gain and output."""
    _positive(input_resistor, "Input resistor")
    _positive(feedback_resistor, "Feedback resistor")
    gain = 1 + feedback_resistor / input_resistor
    return {"gain": gain, "output": input_voltage * gain}


def voltage_follower(input_voltage):
    """Return unity gain follower output."""
    return {"gain": 1.0, "output": input_voltage}


def summing_amplifier(v1, v2, v3, r1, r2, r3, feedback_resistor):
    """Calculate a three-input inverting summing amplifier."""
    for value, label in ((r1, "R1"), (r2, "R2"), (r3, "R3"), (feedback_resistor, "Feedback resistor")):
        _positive(value, label)
    output = -feedback_resistor * (v1 / r1 + v2 / r2 + v3 / r3)
    return {"output": output, "feedback_resistor": feedback_resistor}


def differential_amplifier(v1, v2, input_resistor, feedback_resistor):
    """Calculate a matched-resistor differential amplifier."""
    _positive(input_resistor, "Input resistor")
    _positive(feedback_resistor, "Feedback resistor")
    gain = feedback_resistor / input_resistor
    return {"gain": gain, "output": gain * (v2 - v1)}


def voltage_gain(input_voltage, output_voltage):
    """Calculate linear voltage gain and decibels."""
    if input_voltage == 0:
        raise CalculatorError("Input voltage cannot be zero.")
    gain = output_voltage / input_voltage
    if gain == 0:
        raise CalculatorError("Output voltage cannot be zero when calculating dB gain.")
    return {"gain": gain, "db": 20 * math.log10(abs(gain)), "inverted": gain < 0}
