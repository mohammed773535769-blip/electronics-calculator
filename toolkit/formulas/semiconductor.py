"""Semiconductor and transistor bias formulas."""

from calculators import CalculatorError


def _positive(value, label):
    if value <= 0:
        raise CalculatorError(f"{label} must be greater than zero.")


def zener_series_circuit(input_voltage, zener_voltage, load_current, zener_min_current):
    """Design a Zener shunt regulator series resistor."""
    _positive(input_voltage, "Input voltage")
    _positive(zener_voltage, "Zener voltage")
    _positive(load_current, "Load current")
    _positive(zener_min_current, "Minimum Zener current")
    if zener_voltage >= input_voltage:
        raise CalculatorError("Input voltage must be greater than Zener voltage.")

    resistance = (input_voltage - zener_voltage) / (load_current + zener_min_current)
    resistor_power = (input_voltage - zener_voltage) ** 2 / resistance
    maximum_zener_current = (input_voltage - zener_voltage) / resistance
    zener_power = zener_voltage * maximum_zener_current
    return {
        "resistance": resistance,
        "resistor_power": resistor_power,
        "zener_current": maximum_zener_current,
        "zener_power": zener_power,
        "load_current": load_current,
    }


def bjt_voltage_divider_bias(vcc, r1, r2, re, rc, beta, vbe):
    """Calculate simplified voltage-divider BJT bias values."""
    for value, label in (
        (vcc, "VCC"),
        (r1, "R1"),
        (r2, "R2"),
        (re, "RE"),
        (rc, "RC"),
        (beta, "Current gain"),
        (vbe, "Base-emitter voltage"),
    ):
        _positive(value, label)
    if beta <= 1:
        raise CalculatorError("Current gain must be greater than 1.")

    base_voltage = vcc * r2 / (r1 + r2)
    emitter_voltage = base_voltage - vbe
    if emitter_voltage <= 0:
        raise CalculatorError("The divider does not provide enough base voltage to turn on the transistor.")

    emitter_current = emitter_voltage / re
    base_current = emitter_current / (beta + 1)
    collector_current = beta * base_current
    collector_voltage = vcc - collector_current * rc
    collector_emitter = collector_voltage - emitter_voltage
    return {
        "base_voltage": base_voltage,
        "emitter_voltage": emitter_voltage,
        "emitter_current": emitter_current,
        "base_current": base_current,
        "collector_current": collector_current,
        "collector_voltage": collector_voltage,
        "vce": collector_emitter,
    }


def mosfet_gate_resistor(input_capacitance, rise_time, drive_voltage):
    """Estimate a gate resistor from the first-order RC rise approximation."""
    _positive(input_capacitance, "Gate input capacitance")
    _positive(rise_time, "Desired rise time")
    _positive(drive_voltage, "Gate drive voltage")
    resistance = rise_time / (2.2 * input_capacitance)
    peak_current = drive_voltage / resistance
    return {
        "resistance": resistance,
        "peak_current": peak_current,
        "time_constant": resistance * input_capacitance,
    }


def transistor_base_resistor(input_voltage, vbe, collector_current, hfe, overdrive):
    """Calculate a base resistor with an overdrive factor."""
    for value, label in (
        (input_voltage, "Drive voltage"),
        (vbe, "Base-emitter voltage"),
        (collector_current, "Collector current"),
        (hfe, "Minimum hFE"),
        (overdrive, "Overdrive factor"),
    ):
        _positive(value, label)
    if input_voltage <= vbe:
        raise CalculatorError("Drive voltage must be greater than VBE.")
    if hfe <= 1:
        raise CalculatorError("Minimum hFE must be greater than 1.")

    base_current = collector_current / hfe * overdrive
    resistance = (input_voltage - vbe) / base_current
    return {
        "base_current": base_current,
        "resistance": resistance,
        "power": (input_voltage - vbe) * base_current,
    }


def diode_series_resistor(supply_voltage, forward_voltage, current):
    """Calculate a diode series resistor and its power."""
    _positive(supply_voltage, "Supply voltage")
    _positive(current, "Forward current")
    if forward_voltage < 0:
        raise CalculatorError("Forward voltage cannot be negative.")
    if supply_voltage <= forward_voltage:
        raise CalculatorError("Supply voltage must be greater than diode forward voltage.")
    resistance = (supply_voltage - forward_voltage) / current
    return {
        "resistance": resistance,
        "power": current**2 * resistance,
    }


def voltage_regulator(input_voltage, output_voltage, load_current, dropout_voltage):
    """Calculate linear regulator dissipation and efficiency."""
    _positive(input_voltage, "Input voltage")
    _positive(output_voltage, "Output voltage")
    _positive(load_current, "Load current")
    if output_voltage >= input_voltage:
        raise CalculatorError("Output voltage must be less than input voltage.")
    if dropout_voltage < 0:
        raise CalculatorError("Dropout voltage cannot be negative.")

    dissipation = (input_voltage - output_voltage) * load_current
    efficiency = output_voltage / input_voltage * 100
    minimum_input = output_voltage + dropout_voltage
    return {
        "dissipation": dissipation,
        "efficiency": efficiency,
        "minimum_input": minimum_input,
        "margin": input_voltage - minimum_input,
    }
