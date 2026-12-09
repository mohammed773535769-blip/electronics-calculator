"""Circuit analysis and electrical design formulas."""

import math

from calculators import CalculatorError


COPPER_RESISTIVITY = 1.724e-8
ALUMINUM_RESISTIVITY = 2.82e-8


def _positive(value, label):
    if value <= 0:
        raise CalculatorError(f"{label} must be greater than zero.")


def signed_sum(values):
    """Return the algebraic sum for a KVL or KCL equation."""
    if len(values) < 2:
        raise CalculatorError("Enter at least two signed values.")
    return sum(values)


def thevenin(open_circuit_voltage, short_circuit_current):
    """Calculate Thevenin resistance and maximum power transfer values."""
    _positive(short_circuit_current, "Short-circuit current")
    if open_circuit_voltage < 0:
        raise CalculatorError("Open-circuit voltage cannot be negative.")
    resistance = open_circuit_voltage / short_circuit_current
    if resistance <= 0:
        raise CalculatorError("Calculated Thevenin resistance must be positive.")
    return {
        "resistance": resistance,
        "max_power": open_circuit_voltage**2 / (4 * resistance),
        "load_resistance": resistance,
        "load_current": open_circuit_voltage / (2 * resistance),
    }


def norton(short_circuit_current, resistance):
    """Calculate Norton equivalent voltage and power-transfer values."""
    _positive(short_circuit_current, "Short-circuit current")
    _positive(resistance, "Norton resistance")
    voltage = short_circuit_current * resistance
    return {
        "voltage": voltage,
        "max_power": voltage**2 / (4 * resistance),
        "load_resistance": resistance,
        "load_current": short_circuit_current / 2,
    }


def star_to_delta(ra, rb, rc):
    """Convert a star network to its delta equivalent."""
    for value, label in ((ra, "RA"), (rb, "RB"), (rc, "RC")):
        _positive(value, label)
    numerator = ra * rb + rb * rc + rc * ra
    return {
        "rab": numerator / rc,
        "rbc": numerator / ra,
        "rca": numerator / rb,
    }


def delta_to_star(rab, rbc, rca):
    """Convert a delta network to its star equivalent."""
    for value, label in ((rab, "RAB"), (rbc, "RBC"), (rca, "RCA")):
        _positive(value, label)
    total = rab + rbc + rca
    return {
        "ra": rab * rca / total,
        "rb": rab * rbc / total,
        "rc": rbc * rca / total,
    }


def voltage_drop(current, one_way_length, area, resistivity, supply_voltage=None):
    """Calculate two-wire DC voltage drop."""
    for value, label in (
        (current, "Current"),
        (one_way_length, "One-way length"),
        (area, "Conductor area"),
        (resistivity, "Resistivity"),
    ):
        _positive(value, label)
    if supply_voltage is not None:
        _positive(supply_voltage, "Supply voltage")

    resistance = 2 * resistivity * one_way_length / area
    drop = current * resistance
    percent = drop / supply_voltage * 100 if supply_voltage is not None else None
    return {
        "resistance": resistance,
        "drop": drop,
        "percent": percent,
        "load_voltage": supply_voltage - drop if supply_voltage is not None else None,
        "loss": current**2 * resistance,
    }


def wire_area(current, one_way_length, supply_voltage, max_drop_percent, resistivity):
    """Calculate the minimum two-wire conductor area for a voltage-drop limit."""
    for value, label in (
        (current, "Current"),
        (one_way_length, "One-way length"),
        (supply_voltage, "Supply voltage"),
        (max_drop_percent, "Maximum voltage drop"),
        (resistivity, "Resistivity"),
    ):
        _positive(value, label)
    if max_drop_percent >= 100:
        raise CalculatorError("Maximum voltage drop must be below 100%.")

    maximum_drop = supply_voltage * max_drop_percent / 100
    area = 2 * resistivity * one_way_length * current / maximum_drop
    return {"area_m2": area, "area_mm2": area * 1e6, "maximum_drop": maximum_drop}


def battery_life(capacity_ah, load_current, efficiency_percent, depth_of_discharge_percent):
    """Estimate battery runtime in hours."""
    _positive(capacity_ah, "Battery capacity")
    _positive(load_current, "Load current")
    if not 0 < efficiency_percent <= 100:
        raise CalculatorError("Efficiency must be between 0 and 100%.")
    if not 0 < depth_of_discharge_percent <= 100:
        raise CalculatorError("Depth of discharge must be between 0 and 100%.")

    usable_capacity = capacity_ah * efficiency_percent / 100 * depth_of_discharge_percent / 100
    hours = usable_capacity / load_current
    return {
        "hours": hours,
        "days": hours / 24,
        "usable_capacity": usable_capacity,
    }
