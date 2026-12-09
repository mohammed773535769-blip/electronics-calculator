"""Data-driven catalogue of all calculators and reference tools."""

from __future__ import annotations

import math

from calculators import (
    BAND_COLORS,
    MULTIPLIER_COLORS,
    CalculatorError,
    format_engineering,
    ohms_law,
    combine_resistors,
    combine_capacitors,
    impedance,
    voltage_divider,
    voltage_divider_for_r2,
    current_divider,
    led_resistor,
    timer_555,
)
from toolkit.formulas import analysis, embedded, opamp, passive, semiconductor
from toolkit.models import CalcResult, ToolSpec, field
from toolkit.units import (
    UNIT_GROUPS,
    convert_unit,
    format_db,
    format_number,
    nearest_standard_resistance,
    next_standard_wire_area,
    to_base,
)


V_UNITS = ("V", "mV", "kV")
I_UNITS = ("A", "mA", "µA")
R_UNITS = ("Ω", "kΩ", "MΩ")
C_UNITS = ("F", "mF", "µF", "nF", "pF")
L_UNITS = ("H", "mH", "µH")
FREQ_UNITS = ("Hz", "kHz", "MHz")
TIME_UNITS = ("s", "ms", "µs", "ns")
POWER_UNITS = ("W", "mW", "kW")
AREA_UNITS = ("mm²", "m²")
LENGTH_UNITS = ("m", "cm", "mm")
CHARGE_UNITS = ("Ah", "mAh")

DIGIT_COLORS = tuple(BAND_COLORS.keys())
MULTIPLIER_COLORS_LIST = tuple(MULTIPLIER_COLORS.keys())
TOLERANCE_COLORS_LIST = ("Brown", "Red", "Green", "Blue", "Violet", "Grey", "Gold", "Silver")
TEMP_COLORS_LIST = ("Black", "Brown", "Red", "Orange", "Yellow", "Green", "Blue", "Violet", "Grey")

RESISTOR_COLOR_HEX = {
    "Black": "#171A1F",
    "Brown": "#8B5A2B",
    "Red": "#E5484D",
    "Orange": "#F97316",
    "Yellow": "#FACC15",
    "Green": "#22C55E",
    "Blue": "#3B82F6",
    "Violet": "#8B5CF6",
    "Grey": "#94A3B8",
    "White": "#F8FAFC",
    "Gold": "#D4AF37",
    "Silver": "#CBD5E1",
}

CATEGORY_ORDER = ("basics", "passive", "semiconductor", "opamp", "analysis", "embedded")
CATEGORY_INFO = {
    "basics": {
        "title": "Circuit Basics",
        "icon": "◈",
        "description": "Everyday circuit math, dividers, indicators, timing, and unit conversion.",
    },
    "passive": {
        "title": "Passive Components",
        "icon": "R",
        "description": "Resistors, capacitors, inductors, reactance, filters, and resonance.",
    },
    "semiconductor": {
        "title": "Semiconductors",
        "icon": "Q",
        "description": "Diodes, Zener regulators, transistors, MOSFETs, and linear regulators.",
    },
    "opamp": {
        "title": "Operational Amplifiers",
        "icon": "A",
        "description": "Ideal op-amp gain stages, summing, differential, and follower circuits.",
    },
    "analysis": {
        "title": "Circuit Analysis",
        "icon": "Z",
        "description": "Kirchhoff laws, equivalent circuits, conductors, wire sizing, and batteries.",
    },
    "embedded": {
        "title": "Embedded Systems",
        "icon": "⌘",
        "description": "ADC/DAC, timers, PWM, UART, I2C, logic, number bases, and bit operations.",
    },
}


def _eng(value, unit):
    return format_engineering(value, unit)


def _number(value, decimals=4):
    return format_number(value, decimals)


def _fixed(value, unit, decimals=3):
    return f"{value:.{decimals}f} {unit}"


def _percent(value, decimals=3):
    return f"{value:.{decimals}f} %"


def _result(summary, rows, steps, assumptions="", values=None):
    return CalcResult(
        summary=summary,
        values=values or {},
        rows=rows,
        steps=list(steps),
        assumptions=assumptions,
    )


def _first(values, key):
    return values.get(key)


def _require(value, label):
    if value is None:
        raise CalculatorError(f"{label} is required.")
    return value


def _bit_width(bits):
    return max(8, bits)


# ---------------------------------------------------------------------------
# Circuit basics
# ---------------------------------------------------------------------------


def calc_ohms_law(inputs, _context):
    result = ohms_law(
        inputs.get("voltage"),
        inputs.get("current"),
        inputs.get("resistance"),
        inputs.get("power"),
    )
    rows = [
        ("Voltage", _eng(result["voltage"], "V")),
        ("Current", _eng(result["current"], "A")),
        ("Resistance", _eng(result["resistance"], "Ω")),
        ("Power", _eng(result["power"], "W")),
    ]
    steps = [
        "Enter exactly two known quantities and leave the other two blank.",
        "Use V = I × R, I = V / R, and P = V × I.",
        "The remaining values are solved from V, I, R, and P relationships.",
        "Power is shown as real power for a resistive load.",
    ]
    return _result(
        f"V = {_eng(result['voltage'], 'V')}   |   I = {_eng(result['current'], 'A')}",
        rows,
        steps,
        "Assumes a resistive DC load. The exactly-two-values rule prevents over-constrained input.",
        result,
    )


def calc_power(inputs, _context):
    mode = inputs["mode"]
    result = passive.power_calculator(
        mode,
        inputs["voltage"],
        inputs["current"],
        inputs["power_factor"] if mode == "AC single phase" else 1.0,
    )
    rows = [
        ("Real power P", _eng(result["real"], "W")),
        ("Apparent power S", _eng(result["apparent"], "VA")),
        ("Reactive power Q", _eng(result["reactive"], "var")),
        ("Power factor", _percent(result["power_factor"] * 100)),
    ]
    steps = [
        "For DC, P = V × I and S = P.",
        "For single-phase AC, S = V × I and P = S × PF.",
        "Reactive power is Q = √(S² − P²) when the load is linear.",
    ]
    return _result(
        f"{_eng(result['real'], 'W')} real power at {result['power_factor']:.3f} PF",
        rows,
        steps,
        "Single-phase AC only. Three-phase and distorted waveforms need a different analysis.",
        result,
    )


def calc_voltage_divider(inputs, _context):
    mode = inputs["mode"]
    vin = inputs["vin"]
    r1 = inputs["r1"]
    if mode == "Find Vout":
        r2 = inputs["r2"]
        vout = voltage_divider(vin, r1, r2)
    else:
        vout = inputs["vout_target"]
        r2 = voltage_divider_for_r2(vin, r1, vout)
    ratio = vout / vin * 100
    rows = [
        ("Output voltage", _eng(vout, "V")),
        ("Divider ratio", _percent(ratio)),
        ("Upper resistor R1", _eng(r1, "Ω")),
        ("Lower resistor R2", _eng(r2, "Ω")),
    ]
    steps = [
        "The divider equation is Vout = Vin × R2 / (R1 + R2).",
        f"Vout = {vin:.6g} × {r2:.6g} / ({r1:.6g} + {r2:.6g}) = {vout:.6g} V.",
        "The current through both resistors is the same in this unloaded model.",
    ]
    return _result(
        f"Vout = {_eng(vout, 'V')}  ({ratio:.2f}% of Vin)",
        rows,
        steps,
        "Unloaded resistive divider. Any load connected to Vout changes the result.",
        {"vin": vin, "r1": r1, "r2": r2, "vout": vout},
    )


def calc_current_divider(inputs, _context):
    total = inputs["total"]
    r1 = inputs["r1"]
    r2 = inputs["r2"]
    result = current_divider(total, r1, r2)
    rows = [
        ("Current through R1", _eng(result["i1"], "A")),
        ("Current through R2", _eng(result["i2"], "A")),
        ("Total current", _eng(result["total"], "A")),
        ("R1 / R2", f"{r1:.6g} Ω / {r2:.6g} Ω"),
    ]
    steps = [
        "For two parallel resistors, I1 = Itotal × R2 / (R1 + R2).",
        "The larger branch resistor carries the smaller current.",
        "The two branch currents add to the total current.",
    ]
    return _result(
        f"I1 = {_eng(result['i1'], 'A')}   |   I2 = {_eng(result['i2'], 'A')}",
        rows,
        steps,
        "Ideal parallel branches with no source or wiring resistance.",
        {"total": total, "r1": r1, "r2": r2, "i1": result["i1"], "i2": result["i2"]},
    )


def calc_led(inputs, _context):
    supply = inputs["supply"]
    vf = inputs["forward_voltage"]
    current = inputs["current"]
    result = led_resistor(supply, vf, current)
    rows = [
        ("Required series resistor", _eng(result["resistance"], "Ω")),
        ("Resistor power", _eng(result["power"], "W")),
        ("Suggested power rating", _eng(result["recommended_power"], "W")),
        ("LED current", _eng(current, "A")),
    ]
    steps = [
        "The resistor must drop Vsupply − Vforward.",
        "R = (Vsupply − Vforward) / I.",
        "The resistor dissipates P = I²R; choose a resistor rated above the suggested value.",
    ]
    return _result(
        f"Series resistor = {_eng(result['resistance'], 'Ω')}",
        rows,
        steps,
        "Assumes a stable supply and a constant LED forward voltage. Verify the LED current rating.",
        {
            "supply": supply,
            "vf": vf,
            "current": current,
            "resistance": result["resistance"],
        },
    )


def calc_timer(inputs, _context):
    r1 = inputs["r1"]
    r2 = inputs["r2"]
    c = inputs["c"]
    result = timer_555(r1, r2, c)
    rows = [
        ("ON time", _eng(result["on_time"], "s")),
        ("OFF time", _eng(result["off_time"], "s")),
        ("Frequency", _eng(result["frequency"], "Hz")),
        ("Duty cycle", _percent(result["duty_cycle"])),
    ]
    steps = [
        "For the classic 555 astable circuit: Ton = 0.693 × (R1 + R2) × C.",
        "Toff = 0.693 × R2 × C.",
        "Frequency = 1 / (Ton + Toff), and duty = Ton / (Ton + Toff).",
    ]
    return _result(
        f"{_eng(result['frequency'], 'Hz')} at {result['duty_cycle']:.2f}% duty",
        rows,
        steps,
        "Uses the common 0.693 approximation (ln 2) and ideal components. Real timers have tolerance and supply-dependent behavior.",
        {
            "r1": r1,
            "r2": r2,
            "c": c,
            "on_time": result["on_time"],
            "off_time": result["off_time"],
            "frequency": result["frequency"],
            "duty": result["duty_cycle"],
        },
    )


def calc_frequency_period(inputs, _context):
    mode = inputs["mode"]
    if mode == "Frequency to period":
        result = passive.frequency_period(inputs["frequency"], mode)
    else:
        result = passive.frequency_period(inputs["period"], mode)
    rows = [
        ("Frequency", _eng(result["frequency"], "Hz")),
        ("Period", _eng(result["period"], "s")),
    ]
    steps = [
        "Frequency is cycles per second; period is seconds per cycle.",
        "f = 1 / T and T = 1 / f.",
    ]
    return _result(
        f"f = {_eng(result['frequency'], 'Hz')}   |   T = {_eng(result['period'], 's')}",
        rows,
        steps,
        "Period and frequency are exact reciprocals for a repetitive waveform.",
        result,
    )


def calc_unit_converter(inputs, _context):
    result = convert_unit(inputs["value"], inputs["from_unit"], inputs["to_unit"])
    rows = [
        ("Converted value", f"{result['result']:.8g} {inputs['to_unit']}"),
        ("SI base value", f"{result['base']:.8g}"),
        ("Quantity", result["group"]),
    ]
    steps = [
        f"Convert {inputs['value']:.8g} {inputs['from_unit']} to the SI base unit.",
        f"Divide by the conversion factor for {inputs['to_unit']}.",
        "The converter only allows units from the same measurement group.",
    ]
    return _result(
        f"{inputs['value']:.8g} {inputs['from_unit']} = {result['result']:.8g} {inputs['to_unit']}",
        rows,
        steps,
        "Multiplicative SI units only. Temperature offset conversions are not included.",
        result,
    )


# ---------------------------------------------------------------------------
# Passive components
# ---------------------------------------------------------------------------


def calc_resistors(inputs, _context):
    values = inputs["values"]
    result = combine_resistors(values)
    rows = [
        ("Series equivalent", _eng(result["series"], "Ω")),
        ("Parallel equivalent", _eng(result["parallel"], "Ω")),
        ("Number of resistors", str(len(values))),
    ]
    steps = [
        "Series: R_eq = R1 + R2 + ...",
        "Parallel: 1 / R_eq = 1/R1 + 1/R2 + ...",
        "Every entered resistance must be greater than zero.",
    ]
    return _result(
        f"Series {_eng(result['series'], 'Ω')}   |   Parallel {_eng(result['parallel'], 'Ω')}",
        rows,
        steps,
        "Ideal resistors. Tolerance and power rating are not included.",
        {"component_type": "Resistors", "values": values, **result},
    )


def calc_capacitors(inputs, _context):
    values = inputs["values"]
    result = combine_capacitors(values)
    rows = [
        ("Series equivalent", _eng(result["series"], "F")),
        ("Parallel equivalent", _eng(result["parallel"], "F")),
        ("Number of capacitors", str(len(values))),
    ]
    steps = [
        "Parallel: C_eq = C1 + C2 + ...",
        "Series: 1 / C_eq = 1/C1 + 1/C2 + ...",
        "The series formula is the inverse of the resistor series formula.",
    ]
    return _result(
        f"Series {_eng(result['series'], 'F')}   |   Parallel {_eng(result['parallel'], 'F')}",
        rows,
        steps,
        "Ideal capacitors with no leakage or equivalent series resistance.",
        {"component_type": "Capacitors", "values": values, **result},
    )


def calc_network(inputs, _context):
    component_type = inputs["component_type"]
    if component_type == "Resistors":
        values = inputs["resistor_values"]
        unit = "Ω"
    elif component_type == "Capacitors":
        values = inputs["capacitor_values"]
        unit = "F"
    else:
        values = inputs["inductor_values"]
        unit = "H"
    result = passive.network_equivalent(values, component_type)
    rows = [
        ("Circuit type", component_type),
        ("Series equivalent", _eng(result["series"], unit)),
        ("Parallel equivalent", _eng(result["parallel"], unit)),
        ("Component count", str(len(values))),
    ]
    steps = [
        "Resistors and inductors add in series and combine reciprocally in parallel.",
        "Capacitors add in parallel and combine reciprocally in series.",
        "Enter at least two values and use one unit for the whole list.",
    ]
    return _result(
        f"Series {_eng(result['series'], unit)}   |   Parallel {_eng(result['parallel'], unit)}",
        rows,
        steps,
        "Ideal, non-coupled components. Mutual inductance and ESR are ignored.",
        {"component_type": component_type, "values": values, **result},
    )


def calc_color_code(inputs, _context):
    count = int(inputs["band_count"].split()[0])
    colors = [inputs["b1"], inputs["b2"]]
    if count >= 5:
        colors.append(inputs["b3"])
    colors.append(inputs["multiplier"])
    if count >= 4:
        colors.append(inputs["tolerance"])
    if count == 6:
        colors.append(inputs["temperature"])
    result = passive.resistor_bands_decode(colors)
    tolerance_text = (
        f"±{result['tolerance']:.3g}%"
        if result["tolerance"] is not None
        else "Not specified (3-band code)"
    )
    temperature_text = (
        f"{result['temperature']} ppm/°C"
        if result["temperature"] is not None
        else "Not specified"
    )
    rows = [
        ("Resistance", _eng(result["resistance"], "Ω")),
        ("Significant digits", result["digits"]),
        ("Multiplier", f"× {result['multiplier']:.6g}"),
        ("Tolerance", tolerance_text),
        ("Temperature coefficient", temperature_text),
        ("Band sequence", " → ".join(colors)),
    ]
    steps = [
        "For 3- and 4-band parts, the first two colors are significant digits.",
        "For 5- and 6-band parts, the first three colors are significant digits.",
        "The next band is the multiplier; then tolerance; then temperature coefficient for 6 bands.",
        "Resistance = significant digits × multiplier.",
    ]
    visual_colors = [RESISTOR_COLOR_HEX.get(color, "#7C8798") for color in colors]
    return _result(
        f"R = {_eng(result['resistance'], 'Ω')}  {tolerance_text}",
        rows,
        steps,
        "Color interpretation follows the standard band order. Check the physical part if the reading direction is uncertain.",
        {
            "colors": visual_colors,
            "band_count": count,
            "value_text": f"{_eng(result['resistance'], 'Ω')} {tolerance_text}",
            "tolerance_text": f"{count}-band code",
        },
    )


def calc_capacitor_code(inputs, _context):
    code = inputs["code"]
    result = passive.decode_capacitor_code(code)
    rows = [
        ("Picofarads", f"{result['picofarads']:.6g} pF"),
        ("Nanofarads", f"{result['nanofarads']:.6g} nF"),
        ("Microfarads", f"{result['microfarads']:.6g} µF"),
        ("Tolerance letter", result["tolerance_letter"] or "Not specified"),
        ("Tolerance", result["tolerance"] or "Not specified"),
    ]
    steps = [
        "Read the first two digits as the significant value.",
        "The third digit is the number of zeros, in picofarads.",
        "An optional letter gives the tolerance code.",
    ]
    value_text = (
        f"{result['nanofarads']:.6g} nF"
        if result["nanofarads"] >= 1
        else f"{result['picofarads']:.6g} pF"
    )
    return _result(
        f"{code.upper()} = {value_text}",
        rows,
        steps,
        "Standard three-digit ceramic/film code. Large electrolytic capacitors often use a direct value marking instead.",
        {"code": code.upper(), "value_text": value_text, "tolerance": result["tolerance"] or ""},
    )


def calc_rc(inputs, _context):
    r = inputs["r"]
    c = inputs["c"]
    result = passive.rc_time_constant(r, c)
    rows = [
        ("Time constant τ", _eng(result["tau"], "s")),
        ("Cutoff frequency", _eng(result["cutoff"], "Hz")),
        ("5τ settling time", _eng(result["settle"], "s")),
        ("Resistance", _eng(r, "Ω")),
        ("Capacitance", _eng(c, "F")),
    ]
    steps = [
        "τ = R × C.",
        "The −3 dB cutoff for a first-order RC filter is f = 1 / (2πRC).",
        "A common settling estimate is 5τ, which reaches about 99.3% of the final value.",
    ]
    return _result(
        f"τ = {_eng(result['tau'], 's')}   |   f_c = {_eng(result['cutoff'], 'Hz')}",
        rows,
        steps,
        "First-order RC model with an ideal resistor and capacitor.",
        {"r": r, "c": c, **result},
    )


def calc_rl(inputs, _context):
    r = inputs["r"]
    l = inputs["l"]
    result = passive.rl_time_constant(r, l)
    rows = [
        ("Time constant τ", _eng(result["tau"], "s")),
        ("Cutoff frequency", _eng(result["cutoff"], "Hz")),
        ("5τ settling time", _eng(result["settle"], "s")),
        ("Resistance", _eng(r, "Ω")),
        ("Inductance", _eng(l, "H")),
    ]
    steps = [
        "τ = L / R.",
        "The first-order RL cutoff is f = R / (2πL).",
        "The current rises toward its final value with a 5τ settling estimate.",
    ]
    return _result(
        f"τ = {_eng(result['tau'], 's')}   |   f_c = {_eng(result['cutoff'], 'Hz')}",
        rows,
        steps,
        "Ideal inductor with no winding resistance, core loss, or saturation.",
        {"r": r, "l": l, **result},
    )


def calc_rlc(inputs, _context):
    l = inputs["l"]
    c = inputs["c"]
    r = inputs["r"]
    result = passive.rlc_resonance(l, c, r)
    rows = [
        ("Resonant frequency f₀", _eng(result["frequency"], "Hz")),
        ("Reactance at f₀", _eng(result["reactance"], "Ω")),
        ("Quality factor Q", _number(result["quality"])),
        ("Bandwidth", _eng(result["bandwidth"], "Hz")),
    ]
    steps = [
        "f₀ = 1 / (2π√(LC)).",
        "At resonance, XL and XC have equal magnitude but opposite sign.",
        "Q = (1/R) × √(L/C), and bandwidth = f₀ / Q.",
    ]
    return _result(
        f"f₀ = {_eng(result['frequency'], 'Hz')}   |   Q = {result['quality']:.3g}",
        rows,
        steps,
        "Series RLC model with ideal components and no mutual inductance.",
        {"l": l, "c": c, "r": r, **result},
    )


def calc_xc(inputs, _context):
    f = inputs["frequency"]
    c = inputs["capacitance"]
    xc = passive.capacitive_reactance(f, c)
    rows = [
        ("Capacitive reactance", _eng(xc, "Ω")),
        ("Frequency", _eng(f, "Hz")),
        ("Capacitance", _eng(c, "F")),
    ]
    steps = [
        "Xc = 1 / (2πfC).",
        "Reactance falls as frequency or capacitance increases.",
    ]
    return _result(
        f"Xc = {_eng(xc, 'Ω')}",
        rows,
        steps,
        "Ideal capacitor. ESR and lead inductance are ignored.",
        {"frequency": f, "c": c, "xc": xc},
    )


def calc_xl(inputs, _context):
    f = inputs["frequency"]
    l = inputs["inductance"]
    xl = passive.inductive_reactance(f, l)
    rows = [
        ("Inductive reactance", _eng(xl, "Ω")),
        ("Frequency", _eng(f, "Hz")),
        ("Inductance", _eng(l, "H")),
    ]
    steps = [
        "XL = 2πfL.",
        "Reactance rises as frequency or inductance increases.",
    ]
    return _result(
        f"XL = {_eng(xl, 'Ω')}",
        rows,
        steps,
        "Ideal inductor. Winding resistance and parasitic capacitance are ignored.",
        {"frequency": f, "l": l, "xl": xl},
    )


def calc_decibel(inputs, _context):
    mode = inputs["mode"]
    if mode in ("Power ratio to dB", "Voltage ratio to dB"):
        result = passive.decibel_calculator(mode, inputs["reference"], inputs["measured"])
        rows = [
            ("Decibel ratio", format_db(result["db"])),
            ("Mode", mode),
            ("Reference value", f"{inputs['reference']:.6g}"),
            ("Measured value", f"{inputs['measured']:.6g}"),
        ]
        summary = f"{format_db(result['db'])}"
        values = result
    elif mode == "Power (W) to dBm":
        result = passive.decibel_calculator(mode, inputs["power_w"])
        rows = [
            ("Power", _eng(result["power"], "W")),
            ("dBm", format_db(result["dbm"], "dBm")),
        ]
        summary = f"{_eng(result['power'], 'W')} = {format_db(result['dbm'], 'dBm')}"
        values = result
    else:
        result = passive.decibel_calculator(mode, inputs["dbm"])
        rows = [
            ("dBm", format_db(result["dbm"], "dBm")),
            ("Power", _eng(result["power"], "W")),
        ]
        summary = f"{format_db(result['dbm'], 'dBm')} = {_eng(result['power'], 'W')}"
        values = result
    steps = [
        "Power ratio: dB = 10 log10(P2 / P1).",
        "Voltage ratio (equal impedance): dB = 20 log10(V2 / V1).",
        "dBm is an absolute power ratio referenced to 1 mW.",
    ]
    return _result(
        summary,
        rows,
        steps,
        "Ratio formulas assume the same impedance for voltage measurements. dBm is a power reference, not a voltage unit.",
        values,
    )


# ---------------------------------------------------------------------------
# Semiconductors
# ---------------------------------------------------------------------------


def calc_zener(inputs, _context):
    result = semiconductor.zener_series_circuit(
        inputs["vin"], inputs["vz"], inputs["load_current"], inputs["zener_min_current"]
    )
    rows = [
        ("Series resistor", _eng(result["resistance"], "Ω")),
        ("Resistor power", _eng(result["resistor_power"], "W")),
        ("Maximum Zener current", _eng(result["zener_current"], "A")),
        ("Maximum Zener power", _eng(result["zener_power"], "W")),
        ("Load current", _eng(result["load_current"], "A")),
    ]
    steps = [
        "The series resistor drops Vin − Vzener.",
        "Size the resistor for the load current plus the minimum Zener current.",
        "Worst-case Zener power occurs at no load, when all resistor current flows in the Zener.",
    ]
    return _result(
        f"Series resistor = {_eng(result['resistance'], 'Ω')}",
        rows,
        steps,
        "Ideal shunt regulator. Verify Zener power, worst-case input, thermal rise, and load range.",
        result,
    )


def calc_bjt_bias(inputs, _context):
    result = semiconductor.bjt_voltage_divider_bias(
        inputs["vcc"],
        inputs["r1"],
        inputs["r2"],
        inputs["re"],
        inputs["rc"],
        inputs["beta"],
        inputs["vbe"],
    )
    rows = [
        ("Base voltage", _eng(result["base_voltage"], "V")),
        ("Emitter voltage", _eng(result["emitter_voltage"], "V")),
        ("Emitter current", _eng(result["emitter_current"], "A")),
        ("Base current", _eng(result["base_current"], "A")),
        ("Collector current", _eng(result["collector_current"], "A")),
        ("Collector voltage", _eng(result["collector_voltage"], "V")),
        ("VCE", _eng(result["vce"], "V")),
    ]
    steps = [
        "Base voltage: Vb = VCC × R2 / (R1 + R2).",
        "Emitter voltage: Ve = Vb − VBE.",
        "Emitter current: Ie = Ve / RE; then Ib = Ie / (β + 1) and Ic = β × Ib.",
        "Collector voltage: Vc = VCC − Ic × RC; VCE = Vc − Ve.",
    ]
    return _result(
        f"IC ≈ {_eng(result['collector_current'], 'A')}   |   VCE = {_eng(result['vce'], 'V')}",
        rows,
        steps,
        "Simplified unloaded voltage-divider bias. It does not guarantee the transistor is in the active region; check VCE and the datasheet.",
        result,
    )


def calc_mosfet_gate(inputs, _context):
    result = semiconductor.mosfet_gate_resistor(
        inputs["ciss"], inputs["rise_time"], inputs["drive_voltage"]
    )
    rows = [
        ("Gate resistor", _eng(result["resistance"], "Ω")),
        ("Peak gate current", _eng(result["peak_current"], "A")),
        ("Gate RC time constant", _eng(result["time_constant"], "s")),
    ]
    steps = [
        "Use the first-order estimate t_rise ≈ 2.2 × R × Ciss.",
        "R_gate ≈ t_rise / (2.2 × Ciss).",
        "Peak current is estimated as Vdrive / Rgate.",
    ]
    return _result(
        f"Gate resistor ≈ {_eng(result['resistance'], 'Ω')}",
        rows,
        steps,
        "First-order estimate only. Gate charge, driver impedance, Miller capacitance, and switching loss are not modeled.",
        result,
    )


def calc_transistor_base(inputs, _context):
    result = semiconductor.transistor_base_resistor(
        inputs["drive_voltage"],
        inputs["vbe"],
        inputs["collector_current"],
        inputs["hfe"],
        inputs["overdrive"],
    )
    rows = [
        ("Base current", _eng(result["base_current"], "A")),
        ("Base resistor", _eng(result["resistance"], "Ω")),
        ("Base resistor power", _eng(result["power"], "W")),
    ]
    steps = [
        "Start with the minimum base current needed for the collector load.",
        "Ib = Ic / hFE × overdrive.",
        "Rb = (Vdrive − VBE) / Ib.",
    ]
    return _result(
        f"Base resistor ≈ {_eng(result['resistance'], 'Ω')}",
        rows,
        steps,
        "Uses a minimum hFE and an overdrive factor. Verify saturation, load current, and base-emitter ratings.",
        result,
    )


def calc_diode_series(inputs, _context):
    result = semiconductor.diode_series_resistor(
        inputs["supply"], inputs["forward_voltage"], inputs["current"]
    )
    rows = [
        ("Series resistor", _eng(result["resistance"], "Ω")),
        ("Resistor power", _eng(result["power"], "W")),
    ]
    steps = [
        "The resistor drops the difference between supply and diode forward voltage.",
        "R = (Vsupply − Vforward) / I.",
        "P = I²R; choose a resistor with margin.",
    ]
    return _result(
        f"Series resistor = {_eng(result['resistance'], 'Ω')}",
        rows,
        steps,
        "Assumes a constant forward voltage. For high-current or precision work, use the diode datasheet curve.",
        result,
    )


def calc_regulator(inputs, _context):
    result = semiconductor.voltage_regulator(
        inputs["vin"], inputs["vout"], inputs["load_current"], inputs["dropout"]
    )
    rows = [
        ("Regulator dissipation", _eng(result["dissipation"], "W")),
        ("Ideal efficiency", _percent(result["efficiency"])),
        ("Minimum input voltage", _eng(result["minimum_input"], "V")),
        ("Input margin", _eng(result["margin"], "V")),
    ]
    steps = [
        "Linear regulator dissipation: P = (Vin − Vout) × Iload.",
        "Ideal efficiency: η = Vout / Vin × 100%.",
        "Minimum input for regulation is Vout + dropout.",
    ]
    return _result(
        f"Pdiss = {_eng(result['dissipation'], 'W')}   |   η = {result['efficiency']:.2f}%",
        rows,
        steps,
        "Ideal linear regulator. Quiescent current, thermal resistance, and heatsink design are not included.",
        result,
    )


# ---------------------------------------------------------------------------
# Operational amplifiers
# ---------------------------------------------------------------------------


def calc_opamp_inverting(inputs, _context):
    result = opamp.inverting_amplifier(inputs["vin"], inputs["rin"], inputs["rf"])
    rows = [
        ("Voltage gain", f"{result['gain']:.4f}"),
        ("Output voltage", _eng(result["output"], "V")),
        ("Input resistor", _eng(inputs["rin"], "Ω")),
        ("Feedback resistor", _eng(inputs["rf"], "Ω")),
    ]
    steps = [
        "For an ideal inverting amplifier, gain = −Rf / Rin.",
        "Vout = Vin × gain.",
        "The inverting input is treated as a virtual ground.",
    ]
    return _result(
        f"Gain = {result['gain']:.3f}   |   Vout = {_eng(result['output'], 'V')}",
        rows,
        steps,
        "Ideal op-amp with infinite open-loop gain and zero input current. Output swing and supply rails are not modeled.",
        {
            "config": "inverting",
            "gain": result["gain"],
            "output": result["output"],
            "vin": inputs["vin"],
            "rin": inputs["rin"],
            "rf": inputs["rf"],
        },
    )


def calc_opamp_noninv(inputs, _context):
    result = opamp.non_inverting_amplifier(inputs["vin"], inputs["rin"], inputs["rf"])
    rows = [
        ("Voltage gain", f"{result['gain']:.4f}"),
        ("Output voltage", _eng(result["output"], "V")),
        ("Input resistor", _eng(inputs["rin"], "Ω")),
        ("Feedback resistor", _eng(inputs["rf"], "Ω")),
    ]
    steps = [
        "For an ideal non-inverting amplifier, gain = 1 + Rf / Rin.",
        "Vout = Vin × gain.",
        "The input signal is applied to the non-inverting input.",
    ]
    return _result(
        f"Gain = {result['gain']:.3f}   |   Vout = {_eng(result['output'], 'V')}",
        rows,
        steps,
        "Ideal op-amp. Gain-bandwidth, slew rate, input bias current, and output swing are not modeled.",
        {
            "config": "non_inverting",
            "gain": result["gain"],
            "output": result["output"],
            "vin": inputs["vin"],
            "rin": inputs["rin"],
            "rf": inputs["rf"],
        },
    )


def calc_opamp_follower(inputs, _context):
    result = opamp.voltage_follower(inputs["vin"])
    rows = [
        ("Voltage gain", "1.000"),
        ("Output voltage", _eng(result["output"], "V")),
    ]
    steps = [
        "A voltage follower has unity gain.",
        "The output is connected directly to the inverting input.",
    ]
    return _result(
        f"Vout = {_eng(result['output'], 'V')} (unity gain)",
        rows,
        steps,
        "Ideal follower. Input common-mode range and output swing depend on the op-amp supply.",
        {"config": "follower", "gain": 1.0, "output": result["output"], "vin": inputs["vin"]},
    )


def calc_opamp_summing(inputs, _context):
    result = opamp.summing_amplifier(
        inputs["v1"],
        inputs["v2"],
        inputs["v3"],
        inputs["r1"],
        inputs["r2"],
        inputs["r3"],
        inputs["rf"],
    )
    rows = [
        ("Output voltage", _eng(result["output"], "V")),
        ("Feedback resistor", _eng(result["feedback_resistor"], "Ω")),
        ("V1 contribution", _eng(-inputs["rf"] * inputs["v1"] / inputs["r1"], "V")),
        ("V2 contribution", _eng(-inputs["rf"] * inputs["v2"] / inputs["r2"], "V")),
        ("V3 contribution", _eng(-inputs["rf"] * inputs["v3"] / inputs["r3"], "V")),
    ]
    steps = [
        "For an inverting summing amplifier: Vout = −Rf × (V1/R1 + V2/R2 + V3/R3).",
        "Each input contributes independently through its own resistor.",
    ]
    return _result(
        f"Vout = {_eng(result['output'], 'V')}",
        rows,
        steps,
        "Ideal op-amp and matched resistor assumptions. Output clipping is not modeled.",
        {"config": "summing", "output": result["output"], "rf": inputs["rf"]},
    )


def calc_opamp_differential(inputs, _context):
    result = opamp.differential_amplifier(
        inputs["v1"], inputs["v2"], inputs["rin"], inputs["rf"]
    )
    rows = [
        ("Differential gain", f"{result['gain']:.4f}"),
        ("Output voltage", _eng(result["output"], "V")),
        ("Input resistor", _eng(inputs["rin"], "Ω")),
        ("Feedback resistor", _eng(inputs["rf"], "Ω")),
    ]
    steps = [
        "For a matched-resistor differential amplifier, gain = Rf / Rin.",
        "Vout = gain × (V2 − V1).",
        "Resistor matching is important for common-mode rejection.",
    ]
    return _result(
        f"Gain = {result['gain']:.3f}   |   Vout = {_eng(result['output'], 'V')}",
        rows,
        steps,
        "Assumes the two input resistor pairs are perfectly matched. Mismatch reduces common-mode rejection.",
        {
            "config": "differential",
            "gain": result["gain"],
            "output": result["output"],
            "rin": inputs["rin"],
            "rf": inputs["rf"],
        },
    )


def calc_opamp_gain(inputs, _context):
    result = opamp.voltage_gain(inputs["vin"], inputs["vout"])
    rows = [
        ("Linear voltage gain", f"{result['gain']:.5f}"),
        ("Gain in dB", format_db(result["db"])),
        ("Inverting", "Yes" if result["inverted"] else "No"),
    ]
    steps = [
        "Voltage gain = Vout / Vin.",
        "For voltage, dB gain = 20 log10(|gain|).",
        "A negative linear gain indicates phase inversion.",
    ]
    return _result(
        f"Gain = {result['gain']:.4f}   |   {format_db(result['db'])}",
        rows,
        steps,
        "This is a measured or specified voltage ratio; it is not an op-amp open-loop gain model.",
        result,
    )


# ---------------------------------------------------------------------------
# Circuit analysis
# ---------------------------------------------------------------------------


def calc_impedance(inputs, _context):
    r = inputs["r"]
    l = inputs["l"]
    c = inputs["c"]
    f = inputs["frequency"]
    result = impedance(r, l, c, f)
    phase = math.degrees(math.atan2(result["xl"] - result["xc"], r)) if r else 90.0
    rows = [
        ("Inductive reactance", _eng(result["xl"], "Ω")),
        ("Capacitive reactance", _eng(result["xc"], "Ω")),
        ("Total impedance", _eng(result["z"], "Ω")),
        ("Phase angle", f"{phase:.3f}°"),
    ]
    steps = [
        "XL = 2πfL and XC = 1/(2πfC).",
        "For series RLC, Z = √(R² + (XL − XC)²).",
        "Phase = atan2(XL − XC, R).",
    ]
    return _result(
        f"Z = {_eng(result['z'], 'Ω')} at {phase:.2f}°",
        rows,
        steps,
        "Series RLC model with ideal components. Phase is positive when the circuit is inductive.",
        {"r": r, "l": l, "c": c, "frequency": f, **result},
    )


def calc_kvl(inputs, _context):
    total = analysis.signed_sum(inputs["values"])
    status = "Balanced loop" if abs(total) < 1e-12 else "Not balanced"
    rows = [
        ("Signed sum", _eng(total, "V")),
        ("Interpretation", status),
        ("Number of entries", str(len(inputs["values"]))),
    ]
    steps = [
        "Choose a loop direction.",
        "Assign one sign to voltage rises and the opposite sign to voltage drops.",
        "The algebraic sum around a closed loop should be zero.",
    ]
    return _result(
        f"ΣV = {_eng(total, 'V')}",
        rows,
        steps,
        "KVL is a signed sum. A nonzero result means the entered values or signs do not form a balanced loop.",
        {"sum": total},
    )


def calc_kcl(inputs, _context):
    total = analysis.signed_sum(inputs["values"])
    status = "Balanced node" if abs(total) < 1e-15 else "Not balanced"
    rows = [
        ("Signed sum", _eng(total, "A")),
        ("Interpretation", status),
        ("Number of entries", str(len(inputs["values"]))),
    ]
    steps = [
        "Choose a sign convention, for example positive for currents leaving the node.",
        "Apply the convention consistently to every current.",
        "The algebraic sum at a node should be zero.",
    ]
    return _result(
        f"ΣI = {_eng(total, 'A')}",
        rows,
        steps,
        "KCL is a signed sum. A nonzero result means the entered values or signs do not balance.",
        {"sum": total},
    )


def calc_thevenin(inputs, _context):
    result = analysis.thevenin(inputs["voc"], inputs["isc"])
    rows = [
        ("Thevenin voltage", _eng(inputs["voc"], "V")),
        ("Thevenin resistance", _eng(result["resistance"], "Ω")),
        ("Maximum load power", _eng(result["max_power"], "W")),
        ("Load resistance for max power", _eng(result["load_resistance"], "Ω")),
        ("Load current at max power", _eng(result["load_current"], "A")),
    ]
    steps = [
        "VTh is the open-circuit output voltage.",
        "RTh = Voc / Isc for a linear source.",
        "Maximum power transfer occurs when Rload = RTh.",
    ]
    return _result(
        f"VTh = {_eng(inputs['voc'], 'V')}   |   RTh = {_eng(result['resistance'], 'Ω')}",
        rows,
        steps,
        "Linear source model. Voc and Isc must be measured or specified under consistent conditions.",
        {"voc": inputs["voc"], "isc": inputs["isc"], **result},
    )


def calc_norton(inputs, _context):
    result = analysis.norton(inputs["isc"], inputs["rn"])
    rows = [
        ("Norton current", _eng(inputs["isc"], "A")),
        ("Norton resistance", _eng(inputs["rn"], "Ω")),
        ("Norton voltage", _eng(result["voltage"], "V")),
        ("Maximum load power", _eng(result["max_power"], "W")),
        ("Load current at max power", _eng(result["load_current"], "A")),
    ]
    steps = [
        "A Norton source is a current source in parallel with R_N.",
        "V_N = I_N × R_N.",
        "Maximum power transfer occurs when Rload = R_N.",
    ]
    return _result(
        f"IN = {_eng(inputs['isc'], 'A')}   |   RN = {_eng(inputs['rn'], 'Ω')}",
        rows,
        steps,
        "Linear source model. The Norton and Thevenin forms are equivalent when converted correctly.",
        {"isc": inputs["isc"], "rn": inputs["rn"], **result},
    )


def calc_star_delta(inputs, _context):
    result = analysis.star_to_delta(inputs["ra"], inputs["rb"], inputs["rc"])
    rows = [
        ("R_AB", _eng(result["rab"], "Ω")),
        ("R_BC", _eng(result["rbc"], "Ω")),
        ("R_CA", _eng(result["rca"], "Ω")),
    ]
    steps = [
        "Compute S = RA×RB + RB×RC + RC×RA.",
        "R_AB = S / RC, R_BC = S / RA, and R_CA = S / RB.",
    ]
    return _result(
        f"RAB = {_eng(result['rab'], 'Ω')}   |   RBC = {_eng(result['rbc'], 'Ω')}",
        rows,
        steps,
        "Resistive star-to-delta transformation. All three resistors must be positive.",
        result,
    )


def calc_delta_star(inputs, _context):
    result = analysis.delta_to_star(inputs["rab"], inputs["rbc"], inputs["rca"])
    rows = [
        ("R_A", _eng(result["ra"], "Ω")),
        ("R_B", _eng(result["rb"], "Ω")),
        ("R_C", _eng(result["rc"], "Ω")),
    ]
    steps = [
        "Compute the sum of the three delta resistors.",
        "RA = RAB×RCA / sum, RB = RAB×RBC / sum, and RC = RBC×RCA / sum.",
    ]
    return _result(
        f"RA = {_eng(result['ra'], 'Ω')}   |   RB = {_eng(result['rb'], 'Ω')}",
        rows,
        steps,
        "Resistive delta-to-star transformation. All three resistors must be positive.",
        result,
    )


def calc_voltage_drop(inputs, _context):
    resistivity = 1.724e-8 if inputs["conductor"] == "Copper" else 2.82e-8
    result = analysis.voltage_drop(
        inputs["current"],
        inputs["length"],
        inputs["area"],
        resistivity,
        inputs.get("supply_voltage"),
    )
    rows = [
        ("Loop resistance", _eng(result["resistance"], "Ω")),
        ("Voltage drop", _eng(result["drop"], "V")),
        ("Drop percentage", _percent(result["percent"]) if result["percent"] is not None else "Supply not entered"),
        ("Load voltage", _eng(result["load_voltage"], "V") if result["load_voltage"] is not None else "Supply not entered"),
        ("Conductor loss", _eng(result["loss"], "W")),
        ("Conductor", inputs["conductor"]),
    ]
    steps = [
        "The two-wire loop resistance is R = 2ρL / A.",
        "Voltage drop is Vdrop = I × R.",
        "Percentage drop is Vdrop / Vsupply × 100%.",
    ]
    return _result(
        f"Vdrop = {_eng(result['drop'], 'V')}",
        rows,
        steps,
        "DC or resistive-load estimate using resistivity at roughly 20°C. AC skin effect, temperature rise, and connector loss are ignored.",
        result,
    )


def calc_wire_size(inputs, _context):
    resistivity = 1.724e-8 if inputs["conductor"] == "Copper" else 2.82e-8
    result = analysis.wire_area(
        inputs["current"],
        inputs["length"],
        inputs["supply_voltage"],
        inputs["max_drop_percent"],
        resistivity,
    )
    standard = next_standard_wire_area(result["area_mm2"])
    rows = [
        ("Minimum conductor area", f"{result['area_mm2']:.4g} mm²"),
        ("Maximum allowed drop", _eng(result["maximum_drop"], "V")),
        ("Next standard area", f"{standard:.4g} mm²" if standard else "Above table range"),
        ("Conductor", inputs["conductor"]),
    ]
    steps = [
        "Allowed drop = Vsupply × max drop% / 100.",
        "Minimum area = 2ρLI / allowed drop.",
        "Round up to the next listed standard metric area.",
    ]
    return _result(
        f"Minimum area = {result['area_mm2']:.4g} mm²",
        rows,
        steps,
        "Voltage-drop sizing only. It does not replace insulation, ampacity, bundling, temperature, or code requirements.",
        result,
    )


def calc_battery(inputs, _context):
    result = analysis.battery_life(
        inputs["capacity"], inputs["load_current"], inputs["efficiency"], inputs["depth"]
    )
    rows = [
        ("Usable capacity", _eng(result["usable_capacity"], "Ah")),
        ("Runtime", f"{result['hours']:.3f} h"),
        ("Runtime in days", f"{result['days']:.3f} days"),
    ]
    steps = [
        "Usable capacity = rated capacity × efficiency × depth of discharge.",
        "Runtime = usable capacity / load current.",
    ]
    return _result(
        f"Estimated runtime = {result['hours']:.2f} h",
        rows,
        steps,
        "Constant-current estimate. Battery aging, temperature, Peukert effect, converter loss, and cutoff voltage are not modeled.",
        result,
    )


# ---------------------------------------------------------------------------
# Embedded systems
# ---------------------------------------------------------------------------


def calc_adc(inputs, _context):
    result = embedded.adc_resolution(
        inputs["bits"], inputs["vref"], inputs.get("input_voltage")
    )
    rows = [
        ("Resolution levels", f"{result['levels']}"),
        ("LSB size", _eng(result["lsb"], "V")),
        ("Maximum code", f"{result['maximum_code']}"),
        ("Maximum input (full-scale − 1 LSB)", _eng(result["maximum_input"], "V")),
        ("Quantization error (±½ LSB)", _eng(result["quantization_error"], "V")),
    ]
    if result["code"] is not None:
        rows.extend(
            [
                ("Measured code", f"{result['code']}"),
                ("Reconstructed voltage", _eng(result["reconstructed"], "V")),
            ]
        )
    steps = [
        "An N-bit ADC has 2^N conversion levels and codes 0 through 2^N − 1.",
        "LSB = VREF / 2^N.",
        "The input code is floor(Vin / LSB), clamped to the maximum code.",
    ]
    return _result(
        f"LSB = {_eng(result['lsb'], 'V')}   |   {result['levels']} levels",
        rows,
        steps,
        "Ideal unipolar ADC. Reference accuracy, noise, INL/DNL, and sample-and-hold effects are not modeled.",
        result,
    )


def calc_dac(inputs, _context):
    result = embedded.dac_resolution(inputs["bits"], inputs["vref"], inputs["code"])
    rows = [
        ("Output voltage", _eng(result["output"], "V")),
        ("LSB size", _eng(result["lsb"], "V")),
        ("Maximum code", f"{result['maximum_code']}"),
        ("Full-scale output", _eng(result["full_scale"], "V")),
    ]
    steps = [
        "DAC output: Vout = VREF × code / 2^N.",
        "The maximum code is 2^N − 1.",
    ]
    return _result(
        f"Vout = {_eng(result['output'], 'V')} at code {inputs['code']}",
        rows,
        steps,
        "Ideal DAC. Offset, gain error, reference drift, and output buffer limits are not modeled.",
        result,
    )


def calc_pwm_frequency(inputs, _context):
    result = embedded.pwm_frequency(
        inputs["clock"], inputs["prescaler"], inputs["period_register"]
    )
    rows = [
        ("PWM frequency", _eng(result["frequency"], "Hz")),
        ("PWM period", _eng(result["period"], "s")),
        ("Total timer ticks", f"{result['ticks']}"),
    ]
    steps = [
        "fPWM = fclock / (prescaler × period_register).",
        "The period register is the number of counter ticks in one PWM period.",
    ]
    return _result(
        f"fPWM = {_eng(result['frequency'], 'Hz')}",
        rows,
        steps,
        "Generic timer model. Register names and off-by-one conventions differ between microcontrollers.",
        result,
    )


def calc_pwm_duty(inputs, _context):
    result = embedded.pwm_duty(
        inputs["period"], inputs["high_time"], inputs.get("supply_voltage")
    )
    rows = [
        ("Duty cycle", _percent(result["duty"])),
        ("High time", _eng(inputs["high_time"], "s")),
        ("Low time", _eng(result["low_time"], "s")),
        ("Average voltage", _eng(result["average_voltage"], "V") if result["average_voltage"] is not None else "Supply not entered"),
    ]
    steps = [
        "Duty cycle = high time / period × 100%.",
        "Average voltage for a rectangular waveform is Vsupply × duty.",
    ]
    return _result(
        f"Duty = {result['duty']:.2f}%",
        rows,
        steps,
        "Ideal rectangular PWM. Rise/fall time and load dynamics are ignored.",
        {
            "period": inputs["period"],
            "high_time": inputs["high_time"],
            "duty": result["duty"],
            "average_voltage": result["average_voltage"],
        },
    )


def calc_timer_prescaler(inputs, _context):
    result = embedded.timer_prescaler(
        inputs["clock"], inputs["desired_frequency"], int(inputs["bits"])
    )
    rows = [
        ("Prescaler", f"{result['prescaler']}"),
        ("ARR / period register", f"{result['arr']}"),
        ("Total ticks", f"{result['ticks']}"),
        ("Actual frequency", _eng(result["actual"], "Hz")),
        ("Frequency error", f"{result['error']:.4f}%"),
    ]
    steps = [
        "Search for a prescaler and period value that fits the selected timer width.",
        "Actual frequency = clock / (prescaler × ticks).",
        "The ARR value shown is ticks − 1; verify the convention in your MCU reference manual.",
    ]
    return _result(
        f"Prescaler {result['prescaler']}   |   ARR {result['arr']}",
        rows,
        steps,
        "Generic timer search. Some timers use different update/compare register conventions.",
        result,
    )


def calc_uart(inputs, _context):
    result = embedded.uart_baud(
        inputs["clock"], inputs["baud"], int(inputs["oversampling"])
    )
    rows = [
        ("Ideal divider", f"{result['divider']:.6f}"),
        ("Rounded divider", f"{result['rounded_divider']}"),
        ("Actual baud", f"{result['actual_baud']:.3f}"),
        ("Baud error", f"{result['error']:.4f}%"),
    ]
    steps = [
        "Generic divider = fclock / (oversampling × desired baud).",
        "Round the divider to the nearest integer the peripheral accepts.",
        "Actual baud = fclock / (oversampling × rounded divider).",
    ]
    return _result(
        f"Actual baud = {result['actual_baud']:.2f}",
        rows,
        steps,
        "Generic integer-clock reference. Use the MCU reference manual for the exact register value and error budget.",
        result,
    )


def calc_i2c(inputs, _context):
    try:
        address = int(str(inputs["address"]).strip(), 0)
    except ValueError:
        raise CalculatorError("I2C address must be a decimal or 0x-prefixed hexadecimal number.") from None
    result = embedded.i2c_addresses(address)
    rows = [
        ("Seven-bit address", f"0x{result['seven_bit']:02X} ({result['seven_bit']})"),
        ("Write byte", f"0x{result['write']:02X}"),
        ("Read byte", f"0x{result['read']:02X}"),
        ("Reserved range", "Yes" if result["reserved"] else "No"),
    ]
    steps = [
        "A seven-bit address is shifted left by one bit.",
        "Set the least-significant bit to 0 for write and 1 for read.",
        "The reserved ranges 0x00–0x07 and 0x78–0x7F are not for ordinary devices.",
    ]
    return _result(
        f"Write 0x{result['write']:02X}   |   Read 0x{result['read']:02X}",
        rows,
        steps,
        "Seven-bit address convention. Some datasheets quote an eight-bit address that already includes the read/write bit.",
        result,
    )


def calc_logic(inputs, _context):
    result = embedded.logic_gate(int(inputs["a"]), int(inputs["b"]), inputs["gate"])
    rows = [
        ("Gate", inputs["gate"]),
        ("Inputs", f"A={int(inputs['a'])}, B={int(inputs['b'])}"),
        ("Output", str(result["output"])),
    ]
    steps = [
        "Read the selected gate's truth table.",
        "NOT uses input A only; the other two-input gates use A and B.",
    ]
    return _result(
        f"Y = {result['output']}",
        rows,
        steps,
        "Ideal Boolean logic. Input thresholds, propagation delay, and loading are not modeled.",
        {"gate": inputs["gate"], "a": int(inputs["a"]), "b": int(inputs["b"]), **result},
    )


def calc_arduino_led(inputs, _context):
    result = embedded.arduino_led_resistor(
        inputs["forward_voltage"], inputs["current"], inputs["supply"], inputs["series"]
    )
    rows = [
        ("Required resistance", _eng(result["required"], "Ω")),
        ("Selected standard resistor", _eng(result["selected"], "Ω")),
        ("Actual LED current", _eng(result["actual_current"], "A")),
        ("Resistor power", _eng(result["power"], "W")),
        ("E-series", inputs["series"]),
    ]
    steps = [
        "R = (Vsupply − Vforward) / I.",
        "Choose the next standard value in the selected E-series.",
        "Recompute the actual current with the selected resistor.",
    ]
    return _result(
        f"Use {_eng(result['selected'], 'Ω')} (E-series)",
        rows,
        steps,
        "Assumes a 5 V Arduino-style output unless you change the supply voltage. Check the actual pin current limit.",
        {
            "supply": inputs["supply"],
            "vf": inputs["forward_voltage"],
            "current": result["actual_current"],
            "resistance": result["selected"],
        },
    )


def calc_base_converter(inputs, _context):
    result = embedded.base_converter(inputs["value"], inputs["base"])
    rows = [
        ("Decimal", str(result["decimal"])),
        ("Binary", result["binary"]),
        ("Octal", result["octal"]),
        ("Hexadecimal", result["hexadecimal"]),
    ]
    steps = [
        "Parse the entered value using the selected input base.",
        "Format the same integer in binary, octal, decimal, and hexadecimal.",
    ]
    return _result(
        f"0x{result['hexadecimal']}   |   {result['decimal']}",
        rows,
        steps,
        "Non-negative integers only. Negative values use a different signed representation.",
        result,
    )


def calc_bitwise(inputs, _context):
    result = embedded.bitwise_operation(inputs["a"], inputs["b"], inputs["operation"])
    rows = [
        ("Operation", inputs["operation"]),
        ("Decimal", str(result["decimal"])),
        ("Hexadecimal", f"0x{result['hex']}"),
        ("Binary", result["binary"]),
        ("Display width", f"{result['width']} bits"),
    ]
    steps = [
        "Convert both inputs to integers.",
        "Apply the selected bitwise operation.",
        "The binary display is masked to a byte or the required bit width for negative NOT results.",
    ]
    return _result(
        f"Result = {result['decimal']} (0x{result['hex']})",
        rows,
        steps,
        "Python arbitrary-precision integer semantics. Fixed-width C types can wrap differently.",
        result,
    )


def calc_clock(inputs, _context):
    result = embedded.clock_conversion(inputs["frequency"])
    rows = [
        ("Hertz", f"{result['hz']:.6g} Hz"),
        ("kilohertz", f"{result['khz']:.6g} kHz"),
        ("megahertz", f"{result['mhz']:.6g} MHz"),
        ("gigahertz", f"{result['ghz']:.6g} GHz"),
        ("Period", _eng(result["period"], "s")),
    ]
    steps = [
        "Convert the clock frequency to common units by powers of 1000.",
        "Period = 1 / frequency.",
    ]
    return _result(
        f"{result['mhz']:.6g} MHz   |   T = {_eng(result['period'], 's')}",
        rows,
        steps,
        "A clock frequency and its period are exact reciprocals for a periodic signal.",
        result,
    )


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

BASIC_TOOLS = [
    ToolSpec(
        key="ohms_law",
        title="Ohm's Law",
        category="basics",
        description="Solve voltage, current, resistance, and power from any two known values.",
        formula="V = I × R   •   P = V × I   •   P = I² × R = V² / R",
        icon="Ω",
        fields=(
            field("voltage", "Voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 12", required=False),
            field("current", "Current", units=I_UNITS, default_unit="A", placeholder="e.g. 0.5", required=False),
            field("resistance", "Resistance", units=R_UNITS, default_unit="Ω", placeholder="e.g. 24", required=False),
            field("power", "Power", units=POWER_UNITS, default_unit="W", placeholder="e.g. 6", required=False),
        ),
        calculate=calc_ohms_law,
        keywords=("voltage", "current", "resistance", "power", "basic"),
    ),
    ToolSpec(
        key="power",
        title="Power Calculator",
        category="basics",
        description="Calculate DC or single-phase AC real, apparent, and reactive power.",
        formula="DC: P = V × I   •   AC: S = V × I, P = S × PF, Q = √(S² − P²)",
        icon="P",
        fields=(
            field("mode", "Supply type", kind="choice", choices=("DC", "AC single phase"), default="DC"),
            field("voltage", "Voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 230"),
            field("current", "Current", units=I_UNITS, default_unit="A", placeholder="e.g. 10"),
            field(
                "power_factor",
                "Power factor",
                placeholder="0 to 1",
                default="1.0",
                hint="Use 1.0 for a purely resistive load.",
                visible_if={"mode": "AC single phase"},
            ),
        ),
        calculate=calc_power,
        visual="power_triangle",
        keywords=("power", "watt", "va", "var", "power factor"),
    ),
    ToolSpec(
        key="voltage_divider",
        title="Voltage Divider",
        category="basics",
        description="Find the output voltage or the lower resistor needed for a target voltage.",
        formula="Vout = Vin × R2 / (R1 + R2)",
        icon="V",
        fields=(
            field("mode", "Calculation mode", kind="choice", choices=("Find Vout", "Find R2"), default="Find Vout"),
            field("vin", "Input voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 12"),
            field("r1", "Upper resistor R1", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 10"),
            field(
                "r2",
                "Lower resistor R2",
                units=R_UNITS,
                default_unit="kΩ",
                placeholder="e.g. 4.7",
                visible_if={"mode": "Find Vout"},
            ),
            field(
                "vout_target",
                "Desired output voltage",
                units=V_UNITS,
                default_unit="V",
                placeholder="e.g. 5",
                visible_if={"mode": "Find R2"},
            ),
        ),
        calculate=calc_voltage_divider,
        visual="voltage_divider",
        keywords=("voltage divider", "divider", "vout", "resistor", "sensor"),
    ),
    ToolSpec(
        key="current_divider",
        title="Current Divider",
        category="basics",
        description="Split a total current between two parallel resistors.",
        formula="I1 = Itotal × R2 / (R1 + R2)   •   I2 = Itotal × R1 / (R1 + R2)",
        icon="I",
        fields=(
            field("total", "Total current", units=I_UNITS, default_unit="A", placeholder="e.g. 3"),
            field("r1", "Resistor R1", units=R_UNITS, default_unit="Ω", placeholder="e.g. 100"),
            field("r2", "Resistor R2", units=R_UNITS, default_unit="Ω", placeholder="e.g. 200"),
        ),
        calculate=calc_current_divider,
        visual="current_divider",
        keywords=("current divider", "parallel", "branch current", "resistor"),
    ),
    ToolSpec(
        key="led",
        title="LED Resistor Calculator",
        category="basics",
        description="Choose a safe series resistor and power rating for an LED.",
        formula="R = (Vsupply − Vforward) / I   •   P = I² × R",
        icon="L",
        fields=(
            field("supply", "Supply voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5"),
            field("forward_voltage", "LED forward voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 2"),
            field("current", "LED current", units=I_UNITS, default_unit="mA", placeholder="e.g. 20"),
        ),
        calculate=calc_led,
        visual="led",
        keywords=("led", "series resistor", "indicator", "current limiting"),
    ),
    ToolSpec(
        key="timer",
        title="555 Timer Calculator",
        category="basics",
        description="Calculate astable timing, frequency, duty cycle, and a square wave.",
        formula="Ton = 0.693(R1 + R2)C   •   Toff = 0.693R2C   •   f = 1/(Ton + Toff)",
        icon="555",
        fields=(
            field("r1", "Timing resistor R1", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("r2", "Timing resistor R2", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 10"),
            field("c", "Timing capacitor C", units=C_UNITS, default_unit="µF", placeholder="e.g. 10"),
        ),
        calculate=calc_timer,
        visual="timer555",
        keywords=("555", "timer", "astable", "oscillator", "square wave", "duty"),
    ),
    ToolSpec(
        key="frequency_period",
        title="Frequency & Period Converter",
        category="basics",
        description="Convert between frequency and period for a repetitive signal.",
        formula="f = 1 / T   •   T = 1 / f",
        icon="f",
        fields=(
            field("mode", "Conversion", kind="choice", choices=("Frequency to period", "Period to frequency"), default="Frequency to period"),
            field("frequency", "Frequency", units=FREQ_UNITS, default_unit="Hz", placeholder="e.g. 1000", visible_if={"mode": "Frequency to period"}),
            field("period", "Period", units=TIME_UNITS, default_unit="ms", placeholder="e.g. 1", visible_if={"mode": "Period to frequency"}),
        ),
        calculate=calc_frequency_period,
        keywords=("frequency", "period", "hertz", "seconds", "converter"),
    ),
    ToolSpec(
        key="unit_converter",
        title="Unit Converter",
        category="basics",
        description="Convert values between engineering units in the same measurement group.",
        formula="value_to = value_from × factor_from / factor_to",
        icon="↔",
        fields=(
            field("quantity", "Quantity", kind="choice", choices=tuple(UNIT_GROUPS.keys()), default="Voltage"),
            field("value", "Value", placeholder="e.g. 1000"),
            field("from_unit", "From unit", kind="choice", choices=("V", "mV", "kV"), default="mV"),
            field("to_unit", "To unit", kind="choice", choices=("V", "mV", "kV"), default="V"),
        ),
        calculate=calc_unit_converter,
        keywords=("unit converter", "conversion", "si", "voltage", "current", "resistance"),
    ),
]

PASSIVE_TOOLS = [
    ToolSpec(
        key="resistors",
        title="Resistor Calculator",
        category="passive",
        description="Combine two or more resistors in series and parallel.",
        formula="Series: R1 + R2 + ...   •   Parallel: 1 / (1/R1 + 1/R2 + ...)",
        icon="R",
        fields=(
            field("values", "Resistance values", kind="list", units=R_UNITS, default_unit="Ω", placeholder="100, 220, 330", full_width=True, hint="Separate values with commas or spaces. All values use the selected unit."),
        ),
        calculate=calc_resistors,
        visual="network",
        keywords=("resistor", "series", "parallel", "equivalent"),
    ),
    ToolSpec(
        key="capacitors",
        title="Capacitor Calculator",
        category="passive",
        description="Combine two or more capacitors in series and parallel.",
        formula="Parallel: C1 + C2 + ...   •   Series: 1 / (1/C1 + 1/C2 + ...)",
        icon="C",
        fields=(
            field("values", "Capacitance values", kind="list", units=C_UNITS, default_unit="µF", placeholder="10, 22, 47", full_width=True, hint="Separate values with commas or spaces. All values use the selected unit."),
        ),
        calculate=calc_capacitors,
        visual="network",
        keywords=("capacitor", "series", "parallel", "equivalent"),
    ),
    ToolSpec(
        key="network",
        title="Series & Parallel Network",
        category="passive",
        description="Find the equivalent of a resistor, capacitor, or inductor network.",
        formula="R/L series add; capacitors parallel add. The reverse connection uses reciprocals.",
        icon="RC",
        fields=(
            field("component_type", "Component type", kind="choice", choices=("Resistors", "Capacitors", "Inductors"), default="Resistors"),
            field("resistor_values", "Resistance values", kind="list", units=R_UNITS, default_unit="Ω", placeholder="100, 220, 330", full_width=True, visible_if={"component_type": "Resistors"}),
            field("capacitor_values", "Capacitance values", kind="list", units=C_UNITS, default_unit="µF", placeholder="10, 22, 47", full_width=True, visible_if={"component_type": "Capacitors"}),
            field("inductor_values", "Inductance values", kind="list", units=L_UNITS, default_unit="mH", placeholder="10, 22, 47", full_width=True, visible_if={"component_type": "Inductors"}),
        ),
        calculate=calc_network,
        visual="network",
        keywords=("series parallel", "network", "resistor", "capacitor", "inductor"),
    ),
    ToolSpec(
        key="color_code",
        title="Resistor Color Code",
        category="passive",
        description="Decode 3, 4, 5, or 6-band resistors with live color bands.",
        formula="R = significant digits × multiplier   •   tolerance and temperature bands follow",
        icon="RB",
        fields=(
            field("band_count", "Number of bands", kind="choice", choices=("3 bands", "4 bands", "5 bands", "6 bands"), default="4 bands"),
            field("b1", "Band 1 (digit)", kind="color", choices=DIGIT_COLORS, default="Brown"),
            field("b2", "Band 2 (digit)", kind="color", choices=DIGIT_COLORS, default="Black"),
            field("b3", "Band 3 (digit)", kind="color", choices=DIGIT_COLORS, default="Black", visible_if={"band_count": ("5 bands", "6 bands")}),
            field("multiplier", "Multiplier band", kind="color", choices=MULTIPLIER_COLORS_LIST, default="Red"),
            field("tolerance", "Tolerance band", kind="color", choices=TOLERANCE_COLORS_LIST, default="Gold", visible_if={"band_count": ("4 bands", "5 bands", "6 bands")}),
            field("temperature", "Temperature band", kind="color", choices=TEMP_COLORS_LIST, default="Brown", visible_if={"band_count": "6 bands"}),
        ),
        calculate=calc_color_code,
        visual="resistor",
        keywords=("resistor color code", "color bands", "3 band", "4 band", "5 band", "6 band"),
    ),
    ToolSpec(
        key="capacitor_code",
        title="Capacitor Code Decoder",
        category="passive",
        description="Decode a three-digit capacitor code and optional tolerance letter.",
        formula="C = (first two digits) × 10^(third digit) pF",
        icon="103",
        fields=(
            field("code", "Capacitor code", kind="text", default="104", placeholder="e.g. 104K", hint="Enter three digits, optionally followed by a tolerance letter."),
        ),
        calculate=calc_capacitor_code,
        visual="capacitor",
        keywords=("capacitor code", "104", "103", "ceramic", "tolerance"),
    ),
    ToolSpec(
        key="rc_time",
        title="RC Time Constant",
        category="passive",
        description="Calculate the RC time constant, cutoff frequency, and settling time.",
        formula="τ = R × C   •   f_c = 1 / (2πRC)   •   t_settle ≈ 5τ",
        icon="τ",
        fields=(
            field("r", "Resistance", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("c", "Capacitance", units=C_UNITS, default_unit="µF", placeholder="e.g. 1"),
        ),
        calculate=calc_rc,
        visual="rc_curve",
        keywords=("rc", "time constant", "filter", "cutoff", "settling"),
    ),
    ToolSpec(
        key="rl_time",
        title="RL Time Constant",
        category="passive",
        description="Calculate the RL time constant, cutoff frequency, and settling time.",
        formula="τ = L / R   •   f_c = R / (2πL)   •   t_settle ≈ 5τ",
        icon="τL",
        fields=(
            field("r", "Resistance", units=R_UNITS, default_unit="Ω", placeholder="e.g. 100"),
            field("l", "Inductance", units=L_UNITS, default_unit="mH", placeholder="e.g. 100"),
        ),
        calculate=calc_rl,
        visual="rl_curve",
        keywords=("rl", "time constant", "inductor", "cutoff"),
    ),
    ToolSpec(
        key="rlc_resonance",
        title="RLC Resonance",
        category="passive",
        description="Calculate series resonance, quality factor, and bandwidth.",
        formula="f₀ = 1 / (2π√(LC))   •   Q = (1/R)√(L/C)   •   BW = f₀ / Q",
        icon="f₀",
        fields=(
            field("l", "Inductance", units=L_UNITS, default_unit="mH", placeholder="e.g. 10"),
            field("c", "Capacitance", units=C_UNITS, default_unit="nF", placeholder="e.g. 100"),
            field("r", "Series resistance", units=R_UNITS, default_unit="Ω", placeholder="e.g. 10"),
        ),
        calculate=calc_rlc,
        visual="rlc_response",
        keywords=("rlc", "resonance", "quality factor", "bandwidth", "filter"),
    ),
    ToolSpec(
        key="xc",
        title="Capacitive Reactance",
        category="passive",
        description="Calculate the reactance of a capacitor at a given frequency.",
        formula="Xc = 1 / (2πfC)",
        icon="Xc",
        fields=(
            field("frequency", "Frequency", units=FREQ_UNITS, default_unit="Hz", placeholder="e.g. 1000"),
            field("capacitance", "Capacitance", units=C_UNITS, default_unit="µF", placeholder="e.g. 1"),
        ),
        calculate=calc_xc,
        keywords=("capacitive reactance", "xc", "capacitor", "ac"),
    ),
    ToolSpec(
        key="xl",
        title="Inductive Reactance",
        category="passive",
        description="Calculate the reactance of an inductor at a given frequency.",
        formula="XL = 2πfL",
        icon="XL",
        fields=(
            field("frequency", "Frequency", units=FREQ_UNITS, default_unit="Hz", placeholder="e.g. 1000"),
            field("inductance", "Inductance", units=L_UNITS, default_unit="mH", placeholder="e.g. 10"),
        ),
        calculate=calc_xl,
        keywords=("inductive reactance", "xl", "inductor", "ac"),
    ),
    ToolSpec(
        key="decibel",
        title="Decibel Calculator",
        category="passive",
        description="Convert power/voltage ratios, watts, and dBm.",
        formula="dB = 10 log10(P2/P1)   •   dB = 20 log10(V2/V1)   •   dBm = 10 log10(P/1 mW)",
        icon="dB",
        fields=(
            field("mode", "Conversion", kind="choice", choices=("Power ratio to dB", "Voltage ratio to dB", "Power (W) to dBm", "dBm to power (W)"), default="Power ratio to dB"),
            field("reference", "Reference value", placeholder="e.g. 1", visible_if={"mode": ("Power ratio to dB", "Voltage ratio to dB")}),
            field("measured", "Measured value", placeholder="e.g. 10", visible_if={"mode": ("Power ratio to dB", "Voltage ratio to dB")}),
            field("power_w", "Power", units=("W", "mW"), default_unit="W", placeholder="e.g. 1", visible_if={"mode": "Power (W) to dBm"}),
            field("dbm", "Power level (dBm)", placeholder="e.g. 30", visible_if={"mode": "dBm to power (W)"}),
        ),
        calculate=calc_decibel,
        keywords=("decibel", "db", "dbm", "ratio", "power", "gain"),
    ),
]


SEMICONDUCTOR_TOOLS = [
    ToolSpec(
        key="zener",
        title="Zener Diode Calculator",
        category="semiconductor",
        description="Design a Zener shunt-regulator series resistor and estimate worst-case power.",
        formula="R = (Vin − Vz) / (Iload + Izmin)   •   Pz = Vz × Iz(max)",
        icon="Z",
        fields=(
            field("vin", "Input voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 12"),
            field("vz", "Zener voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5"),
            field("load_current", "Load current", units=I_UNITS, default_unit="mA", placeholder="e.g. 10"),
            field("zener_min_current", "Minimum Zener current", units=I_UNITS, default_unit="mA", placeholder="e.g. 5", hint="A common starting point is 5–10% of the maximum load current."),
        ),
        calculate=calc_zener,
        keywords=("zener", "shunt regulator", "diode", "voltage reference"),
    ),
    ToolSpec(
        key="bjt_bias",
        title="BJT Biasing Calculator",
        category="semiconductor",
        description="Estimate a voltage-divider biased NPN bipolar transistor operating point.",
        formula="Vb = VCC×R2/(R1+R2)   •   Ie = (Vb−VBE)/RE   •   Vc = VCC−Ic×RC",
        icon="BJT",
        fields=(
            field("vcc", "Supply voltage VCC", units=V_UNITS, default_unit="V", placeholder="e.g. 12"),
            field("r1", "Upper bias resistor R1", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 10"),
            field("r2", "Lower bias resistor R2", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 2.2"),
            field("re", "Emitter resistor RE", units=R_UNITS, default_unit="Ω", placeholder="e.g. 1000"),
            field("rc", "Collector resistor RC", units=R_UNITS, default_unit="Ω", placeholder="e.g. 2200"),
            field("beta", "Current gain β (hFE)", placeholder="e.g. 100", default="100"),
            field("vbe", "Base-emitter voltage VBE", units=V_UNITS, default_unit="V", placeholder="e.g. 0.7", default="0.7"),
        ),
        calculate=calc_bjt_bias,
        keywords=("bjt", "transistor", "bias", "base", "collector", "emitter"),
    ),
    ToolSpec(
        key="mosfet_gate",
        title="MOSFET Gate Resistor",
        category="semiconductor",
        description="Estimate a gate resistor from gate capacitance and desired rise time.",
        formula="Rgate ≈ trise / (2.2 × Ciss)   •   Ipeak ≈ Vdrive / Rgate",
        icon="Q",
        fields=(
            field("ciss", "Gate input capacitance Ciss", units=("pF", "nF", "µF"), default_unit="pF", placeholder="e.g. 1000"),
            field("rise_time", "Desired rise time", units=TIME_UNITS, default_unit="ns", placeholder="e.g. 100"),
            field("drive_voltage", "Gate drive voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 10"),
        ),
        calculate=calc_mosfet_gate,
        keywords=("mosfet", "gate resistor", "ciss", "driver", "switching"),
    ),
    ToolSpec(
        key="transistor_base",
        title="Transistor Base Resistor",
        category="semiconductor",
        description="Calculate a BJT base resistor using minimum hFE and an overdrive factor.",
        formula="Ib = Ic / hFE × overdrive   •   Rb = (Vdrive − VBE) / Ib",
        icon="Rb",
        fields=(
            field("drive_voltage", "Drive voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5"),
            field("vbe", "Base-emitter voltage VBE", units=V_UNITS, default_unit="V", placeholder="e.g. 0.7", default="0.7"),
            field("collector_current", "Collector load current", units=I_UNITS, default_unit="mA", placeholder="e.g. 100"),
            field("hfe", "Minimum hFE", placeholder="e.g. 100", default="100"),
            field("overdrive", "Overdrive factor", placeholder="e.g. 2", default="2"),
        ),
        calculate=calc_transistor_base,
        keywords=("transistor", "base resistor", "bjt", "hfe", "switch"),
    ),
    ToolSpec(
        key="diode_series",
        title="Diode Series Resistor",
        category="semiconductor",
        description="Calculate a series resistor for a diode or LED from supply and forward voltage.",
        formula="R = (Vsupply − Vforward) / I   •   P = I²R",
        icon="D",
        fields=(
            field("supply", "Supply voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5"),
            field("forward_voltage", "Diode forward voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 2"),
            field("current", "Forward current", units=I_UNITS, default_unit="mA", placeholder="e.g. 20"),
        ),
        calculate=calc_diode_series,
        keywords=("diode", "series resistor", "forward voltage", "led"),
    ),
    ToolSpec(
        key="regulator",
        title="Voltage Regulator Calculator",
        category="semiconductor",
        description="Estimate linear-regulator dissipation, efficiency, and minimum input.",
        formula="Pdiss = (Vin − Vout) × Iload   •   η = Vout / Vin × 100%",
        icon="Vreg",
        fields=(
            field("vin", "Input voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 12"),
            field("vout", "Output voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5"),
            field("load_current", "Load current", units=I_UNITS, default_unit="A", placeholder="e.g. 0.5"),
            field("dropout", "Dropout voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 2"),
        ),
        calculate=calc_regulator,
        keywords=("voltage regulator", "linear regulator", "dissipation", "efficiency", "dropout"),
    ),
]

OPAMP_TOOLS = [
    ToolSpec(
        key="opamp_inverting",
        title="Inverting Amplifier",
        category="opamp",
        description="Calculate ideal inverting gain and output voltage.",
        formula="Gain = −Rf / Rin   •   Vout = Vin × Gain",
        icon="−A",
        fields=(
            field("vin", "Input voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 1"),
            field("rin", "Input resistor Rin", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("rf", "Feedback resistor Rf", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 10"),
        ),
        calculate=calc_opamp_inverting,
        visual="opamp",
        keywords=("opamp", "inverting", "amplifier", "gain"),
    ),
    ToolSpec(
        key="opamp_noninv",
        title="Non-Inverting Amplifier",
        category="opamp",
        description="Calculate ideal non-inverting gain and output voltage.",
        formula="Gain = 1 + Rf / Rin   •   Vout = Vin × Gain",
        icon="+A",
        fields=(
            field("vin", "Input voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 1"),
            field("rin", "Input resistor Rin", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("rf", "Feedback resistor Rf", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 10"),
        ),
        calculate=calc_opamp_noninv,
        visual="opamp",
        keywords=("opamp", "non-inverting", "amplifier", "gain"),
    ),
    ToolSpec(
        key="opamp_follower",
        title="Voltage Follower",
        category="opamp",
        description="Calculate the unity-gain output of a voltage follower buffer.",
        formula="Vout = Vin   •   Gain = 1",
        icon="1×",
        fields=(
            field("vin", "Input voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 2.5"),
        ),
        calculate=calc_opamp_follower,
        visual="opamp",
        keywords=("opamp", "follower", "buffer", "unity gain"),
    ),
    ToolSpec(
        key="opamp_summing",
        title="Summing Amplifier",
        category="opamp",
        description="Calculate an inverting three-input summing amplifier output.",
        formula="Vout = −Rf × (V1/R1 + V2/R2 + V3/R3)",
        icon="Σ",
        fields=(
            field("v1", "Input V1", units=V_UNITS, default_unit="V", placeholder="e.g. 1"),
            field("v2", "Input V2", units=V_UNITS, default_unit="V", placeholder="e.g. 2"),
            field("v3", "Input V3", units=V_UNITS, default_unit="V", placeholder="e.g. 3"),
            field("r1", "Input resistor R1", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("r2", "Input resistor R2", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("r3", "Input resistor R3", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("rf", "Feedback resistor Rf", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 10"),
        ),
        calculate=calc_opamp_summing,
        visual="opamp",
        keywords=("opamp", "summing", "adder", "mixer"),
    ),
    ToolSpec(
        key="opamp_differential",
        title="Differential Amplifier",
        category="opamp",
        description="Calculate a matched-resistor differential amplifier output.",
        formula="Gain = Rf / Rin   •   Vout = Gain × (V2 − V1)",
        icon="ΔA",
        fields=(
            field("v1", "Input V1", units=V_UNITS, default_unit="V", placeholder="e.g. 1"),
            field("v2", "Input V2", units=V_UNITS, default_unit="V", placeholder="e.g. 3"),
            field("rin", "Input resistor Rin", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 1"),
            field("rf", "Feedback resistor Rf", units=R_UNITS, default_unit="kΩ", placeholder="e.g. 10"),
        ),
        calculate=calc_opamp_differential,
        visual="opamp",
        keywords=("opamp", "differential", "difference", "instrumentation"),
    ),
    ToolSpec(
        key="opamp_gain",
        title="Gain Calculator",
        category="opamp",
        description="Convert an input/output voltage pair to linear gain and decibels.",
        formula="Gain = Vout / Vin   •   dB = 20 log10(|Gain|)",
        icon="G",
        fields=(
            field("vin", "Input voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 1"),
            field("vout", "Output voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 10"),
        ),
        calculate=calc_opamp_gain,
        keywords=("gain", "decibel", "voltage gain", "amplifier"),
    ),
]


ANALYSIS_TOOLS = [
    ToolSpec(
        key="impedance",
        title="Impedance Calculator",
        category="analysis",
        description="Calculate series RLC impedance and phase angle at a frequency.",
        formula="XL = 2πfL   •   XC = 1/(2πfC)   •   Z = √(R² + (XL−XC)²)",
        icon="Z",
        fields=(
            field("r", "Resistance", units=R_UNITS, default_unit="Ω", placeholder="e.g. 100"),
            field("l", "Inductance", units=L_UNITS, default_unit="mH", placeholder="e.g. 10"),
            field("c", "Capacitance", units=C_UNITS, default_unit="µF", placeholder="e.g. 10"),
            field("frequency", "Frequency", units=FREQ_UNITS, default_unit="Hz", placeholder="e.g. 60"),
        ),
        calculate=calc_impedance,
        visual="impedance",
        keywords=("impedance", "rlc", "reactance", "phase", "ac"),
    ),
    ToolSpec(
        key="kvl",
        title="Kirchhoff's Voltage Law",
        category="analysis",
        description="Check a closed loop by summing signed voltage rises and drops.",
        formula="ΣV = 0 around a closed loop",
        icon="KVL",
        fields=(
            field("values", "Signed voltages", kind="list", units=V_UNITS, default_unit="V", placeholder="12, -5, -7", full_width=True, hint="Use one sign for rises and the opposite sign for drops. Separate values with commas or spaces."),
        ),
        calculate=calc_kvl,
        keywords=("kvl", "kirchhoff", "voltage law", "loop"),
    ),
    ToolSpec(
        key="kcl",
        title="Kirchhoff's Current Law",
        category="analysis",
        description="Check a node by summing signed currents entering and leaving.",
        formula="ΣI = 0 at a node",
        icon="KCL",
        fields=(
            field("values", "Signed currents", kind="list", units=I_UNITS, default_unit="mA", placeholder="10, -4, -6", full_width=True, hint="Use positive for currents leaving and negative for currents entering, or the reverse convention consistently."),
        ),
        calculate=calc_kcl,
        keywords=("kcl", "kirchhoff", "current law", "node"),
    ),
    ToolSpec(
        key="thevenin",
        title="Thevenin Equivalent",
        category="analysis",
        description="Find the Thevenin resistance and maximum power-transfer values.",
        formula="VTh = Voc   •   RTh = Voc / Isc   •   Pmax = Voc² / (4RTh)",
        icon="VTh",
        fields=(
            field("voc", "Open-circuit voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 12"),
            field("isc", "Short-circuit current", units=I_UNITS, default_unit="A", placeholder="e.g. 0.5"),
        ),
        calculate=calc_thevenin,
        keywords=("thevenin", "equivalent", "open circuit", "short circuit"),
    ),
    ToolSpec(
        key="norton",
        title="Norton Equivalent",
        category="analysis",
        description="Find the Norton voltage and maximum power-transfer values.",
        formula="VN = IN × RN   •   Pmax = VN² / (4RN)",
        icon="IN",
        fields=(
            field("isc", "Norton current", units=I_UNITS, default_unit="A", placeholder="e.g. 0.5"),
            field("rn", "Norton resistance", units=R_UNITS, default_unit="Ω", placeholder="e.g. 24"),
        ),
        calculate=calc_norton,
        keywords=("norton", "equivalent", "current source", "resistance"),
    ),
    ToolSpec(
        key="star_delta",
        title="Star-Delta Transformation",
        category="analysis",
        description="Convert a three-resistor star network into a delta network.",
        formula="RAB = (RA·RB + RB·RC + RC·RA) / RC",
        icon="Y→Δ",
        fields=(
            field("ra", "Star resistor RA", units=R_UNITS, default_unit="Ω", placeholder="e.g. 10"),
            field("rb", "Star resistor RB", units=R_UNITS, default_unit="Ω", placeholder="e.g. 20"),
            field("rc", "Star resistor RC", units=R_UNITS, default_unit="Ω", placeholder="e.g. 30"),
        ),
        calculate=calc_star_delta,
        keywords=("star delta", "wye delta", "transformation", "network"),
    ),
    ToolSpec(
        key="delta_star",
        title="Delta-Star Transformation",
        category="analysis",
        description="Convert a three-resistor delta network into a star network.",
        formula="RA = RAB·RCA / (RAB + RBC + RCA)",
        icon="Δ→Y",
        fields=(
            field("rab", "Delta resistor RAB", units=R_UNITS, default_unit="Ω", placeholder="e.g. 36.67"),
            field("rbc", "Delta resistor RBC", units=R_UNITS, default_unit="Ω", placeholder="e.g. 110"),
            field("rca", "Delta resistor RCA", units=R_UNITS, default_unit="Ω", placeholder="e.g. 55"),
        ),
        calculate=calc_delta_star,
        keywords=("delta star", "delta wye", "transformation", "network"),
    ),
    ToolSpec(
        key="voltage_drop",
        title="Voltage Drop Calculator",
        category="analysis",
        description="Calculate two-wire DC voltage drop and conductor loss.",
        formula="Rloop = 2ρL / A   •   Vdrop = I × Rloop",
        icon="Vd",
        fields=(
            field("current", "Load current", units=I_UNITS, default_unit="A", placeholder="e.g. 10"),
            field("length", "One-way cable length", units=LENGTH_UNITS, default_unit="m", placeholder="e.g. 20"),
            field("area", "Conductor area", units=AREA_UNITS, default_unit="mm²", placeholder="e.g. 2.5"),
            field("conductor", "Conductor material", kind="choice", choices=("Copper", "Aluminum"), default="Copper"),
            field("supply_voltage", "Supply voltage (optional)", units=V_UNITS, default_unit="V", placeholder="e.g. 24", required=False),
        ),
        calculate=calc_voltage_drop,
        keywords=("voltage drop", "wire", "cable", "copper", "aluminum"),
    ),
    ToolSpec(
        key="wire_size",
        title="Wire Size Calculator",
        category="analysis",
        description="Find the minimum metric conductor area for a voltage-drop limit.",
        formula="Amin = 2ρLI / (Vsupply × drop%)",
        icon="AWG",
        fields=(
            field("current", "Load current", units=I_UNITS, default_unit="A", placeholder="e.g. 10"),
            field("length", "One-way cable length", units=LENGTH_UNITS, default_unit="m", placeholder="e.g. 20"),
            field("supply_voltage", "Supply voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 24"),
            field("max_drop_percent", "Maximum voltage drop", placeholder="e.g. 3", default="3"),
            field("conductor", "Conductor material", kind="choice", choices=("Copper", "Aluminum"), default="Copper"),
        ),
        calculate=calc_wire_size,
        keywords=("wire size", "cable size", "voltage drop", "mm2", "gauge"),
    ),
    ToolSpec(
        key="battery_life",
        title="Battery Life Estimator",
        category="analysis",
        description="Estimate runtime from battery capacity, load current, and usable capacity.",
        formula="Runtime = capacity × efficiency × depth-of-discharge / load current",
        icon="BAT",
        fields=(
            field("capacity", "Battery capacity", units=CHARGE_UNITS, default_unit="Ah", placeholder="e.g. 10"),
            field("load_current", "Average load current", units=I_UNITS, default_unit="mA", placeholder="e.g. 1000"),
            field("efficiency", "Conversion efficiency (%)", placeholder="e.g. 90", default="90"),
            field("depth", "Depth of discharge (%)", placeholder="e.g. 80", default="80"),
        ),
        calculate=calc_battery,
        keywords=("battery", "runtime", "capacity", "mah", "ah"),
    ),
]


EMBEDDED_TOOLS = [
    ToolSpec(
        key="adc",
        title="ADC Resolution Calculator",
        category="embedded",
        description="Calculate ADC levels, LSB size, maximum code, and quantization error.",
        formula="LSB = VREF / 2^N   •   code = floor(Vin / LSB)",
        icon="ADC",
        fields=(
            field("bits", "Resolution (bits)", kind="int", placeholder="e.g. 10", default="10"),
            field("vref", "Reference voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5"),
            field("input_voltage", "Input voltage (optional)", units=V_UNITS, default_unit="V", placeholder="e.g. 2.5", required=False),
        ),
        calculate=calc_adc,
        keywords=("adc", "analog digital", "resolution", "lsb", "quantization"),
    ),
    ToolSpec(
        key="dac",
        title="DAC Resolution Calculator",
        category="embedded",
        description="Calculate DAC output voltage, LSB, and full-scale output.",
        formula="Vout = VREF × code / 2^N",
        icon="DAC",
        fields=(
            field("bits", "Resolution (bits)", kind="int", placeholder="e.g. 8", default="8"),
            field("vref", "Reference voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5"),
            field("code", "DAC code", kind="int", placeholder="e.g. 128", default="128"),
        ),
        calculate=calc_dac,
        keywords=("dac", "digital analog", "resolution", "code", "lsb"),
    ),
    ToolSpec(
        key="pwm_frequency",
        title="PWM Frequency Calculator",
        category="embedded",
        description="Calculate timer PWM frequency from clock, prescaler, and period register.",
        formula="fPWM = fclock / (prescaler × period_register)",
        icon="PWM",
        fields=(
            field("clock", "Timer clock", units=FREQ_UNITS + ("GHz",), default_unit="MHz", placeholder="e.g. 16", default="16"),
            field("prescaler", "Prescaler", kind="int", placeholder="e.g. 8", default="8"),
            field("period_register", "Period register / ARR", kind="int", placeholder="e.g. 1000", default="1000"),
        ),
        calculate=calc_pwm_frequency,
        keywords=("pwm", "timer", "frequency", "prescaler", "arr"),
    ),
    ToolSpec(
        key="pwm_duty",
        title="PWM Duty Cycle Calculator",
        category="embedded",
        description="Calculate duty cycle, high/low time, and average voltage.",
        formula="Duty = high_time / period × 100%   •   Vavg = Vsupply × duty",
        icon="D%",
        fields=(
            field("period", "PWM period", units=TIME_UNITS, default_unit="ms", placeholder="e.g. 1", default="1"),
            field("high_time", "High time", units=TIME_UNITS, default_unit="ms", placeholder="e.g. 0.25", default="0.25"),
            field("supply_voltage", "Supply voltage (optional)", units=V_UNITS, default_unit="V", placeholder="e.g. 5", required=False),
        ),
        calculate=calc_pwm_duty,
        visual="pwm",
        keywords=("pwm", "duty cycle", "average voltage", "high time"),
    ),
    ToolSpec(
        key="timer_prescaler",
        title="Timer Prescaler Calculator",
        category="embedded",
        description="Search for a prescaler and ARR pair for a target timer frequency.",
        formula="f = clock / (prescaler × ticks)   •   ARR = ticks − 1",
        icon="T",
        fields=(
            field("clock", "Timer clock", units=FREQ_UNITS + ("GHz",), default_unit="MHz", placeholder="e.g. 16", default="16"),
            field("desired_frequency", "Desired frequency", units=FREQ_UNITS, default_unit="kHz", placeholder="e.g. 1", default="1"),
            field("bits", "Timer resolution", kind="choice", choices=("8", "16", "32"), default="16"),
        ),
        calculate=calc_timer_prescaler,
        keywords=("timer", "prescaler", "arr", "frequency", "mcu"),
    ),
    ToolSpec(
        key="uart_baud",
        title="UART Baud Rate Calculator",
        category="embedded",
        description="Calculate a generic UART clock divider and baud error.",
        formula="Divider = clock / (oversampling × baud)   •   baud = clock / (oversampling × divider)",
        icon="UART",
        fields=(
            field("clock", "UART clock", units=FREQ_UNITS + ("GHz",), default_unit="MHz", placeholder="e.g. 16", default="16"),
            field("baud", "Desired baud rate", kind="int", placeholder="e.g. 9600", default="9600"),
            field("oversampling", "Oversampling", kind="choice", choices=("8", "16"), default="16"),
        ),
        calculate=calc_uart,
        keywords=("uart", "baud", "serial", "divider", "oversampling"),
    ),
    ToolSpec(
        key="i2c_address",
        title="I2C Address Calculator",
        category="embedded",
        description="Convert a seven-bit I2C address to read/write bus bytes.",
        formula="write = address << 1   •   read = write | 1",
        icon="I2C",
        fields=(
            field("address", "Seven-bit address", kind="text", default="0x3C", placeholder="e.g. 0x3C or 60", hint="Decimal and 0x-prefixed hexadecimal are accepted."),
        ),
        calculate=calc_i2c,
        keywords=("i2c", "address", "read", "write", "seven bit"),
    ),
    ToolSpec(
        key="logic_gate",
        title="Logic Gates Calculator",
        category="embedded",
        description="Evaluate a two-input logic gate or inverter and show its truth table.",
        formula="Y = f(A, B) for AND, OR, NAND, NOR, XOR, XNOR, or NOT A",
        icon="&",
        fields=(
            field("gate", "Logic gate", kind="choice", choices=("AND", "OR", "NAND", "NOR", "XOR", "XNOR", "NOT A"), default="AND"),
            field("a", "Input A", kind="choice", choices=("0", "1"), default="0"),
            field("b", "Input B", kind="choice", choices=("0", "1"), default="0"),
        ),
        calculate=calc_logic,
        visual="logic",
        keywords=("logic gate", "and", "or", "nand", "nor", "xor", "truth table"),
    ),
    ToolSpec(
        key="arduino_led",
        title="Arduino Resistor Calculator",
        category="embedded",
        description="Choose a standard LED resistor for an Arduino-style output.",
        formula="R = (Vsupply − Vf) / I   •   select the next E-series value",
        icon="ARD",
        fields=(
            field("forward_voltage", "LED forward voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 2"),
            field("current", "LED current", units=I_UNITS, default_unit="mA", placeholder="e.g. 20", default="20"),
            field("supply", "Supply / pin voltage", units=V_UNITS, default_unit="V", placeholder="e.g. 5", default="5"),
            field("series", "Preferred series", kind="choice", choices=("E12", "E24"), default="E24"),
        ),
        calculate=calc_arduino_led,
        visual="led",
        keywords=("arduino", "led", "resistor", "e24", "microcontroller"),
    ),
    ToolSpec(
        key="base_converter",
        title="Binary / Decimal / Hex Converter",
        category="embedded",
        description="Convert a non-negative integer between binary, octal, decimal, and hexadecimal.",
        formula="The same integer represented in base 2, 8, 10, and 16",
        icon="0x",
        fields=(
            field("value", "Value", kind="text", default="FF", placeholder="e.g. FF or 255"),
            field("base", "Input base", kind="choice", choices=("Binary", "Octal", "Decimal", "Hexadecimal"), default="Hexadecimal"),
        ),
        calculate=calc_base_converter,
        keywords=("binary", "decimal", "hexadecimal", "octal", "converter"),
    ),
    ToolSpec(
        key="bitwise",
        title="Bitwise Operations Calculator",
        category="embedded",
        description="Evaluate AND, OR, XOR, NOT, and shifts on non-negative integers.",
        formula="bitwise op(A, B)   •   NOT is shown as an unsigned-width mask",
        icon="&|",
        fields=(
            field("a", "Input A", kind="int", default="5", placeholder="e.g. 5"),
            field("b", "Input B / shift count", kind="int", default="3", placeholder="e.g. 3"),
            field("operation", "Operation", kind="choice", choices=("AND", "OR", "XOR", "NOT A", "Shift left", "Shift right"), default="AND"),
        ),
        calculate=calc_bitwise,
        keywords=("bitwise", "and", "or", "xor", "shift", "binary"),
    ),
    ToolSpec(
        key="clock_converter",
        title="Clock Frequency Converter",
        category="embedded",
        description="Convert a clock frequency to Hz, kHz, MHz, GHz, and period.",
        formula="T = 1 / f",
        icon="CLK",
        fields=(
            field("frequency", "Clock frequency", units=FREQ_UNITS + ("GHz",), default_unit="MHz", placeholder="e.g. 16", default="16"),
        ),
        calculate=calc_clock,
        keywords=("clock", "frequency", "period", "mhz", "ghz"),
    ),
    ToolSpec(
        key="ref_uart",
        title="UART Configuration Reference",
        category="embedded",
        description="Common baud rates, frame settings, parity, stop bits, and flow control.",
        formula="Reference table — no calculation",
        icon="REF",
        kind="reference",
        reference_key="uart",
        keywords=("uart", "serial", "baud", "parity", "stop bits"),
    ),
    ToolSpec(
        key="ref_i2c",
        title="I2C Address Reference",
        category="embedded",
        description="Seven-bit address ranges, reserved addresses, and read/write bytes.",
        formula="Reference table — no calculation",
        icon="REF",
        kind="reference",
        reference_key="i2c",
        keywords=("i2c", "address", "reserved", "read", "write"),
    ),
    ToolSpec(
        key="ref_logic_tables",
        title="Logic Gate Truth Tables",
        category="embedded",
        description="Truth tables for AND, OR, NAND, NOR, XOR, XNOR, and NOT.",
        formula="Reference table — no calculation",
        icon="REF",
        kind="reference",
        reference_key="logic_tables",
        keywords=("logic", "truth table", "and", "or", "xor"),
    ),
]


ALL_TOOLS = (
    BASIC_TOOLS
    + PASSIVE_TOOLS
    + SEMICONDUCTOR_TOOLS
    + OPAMP_TOOLS
    + ANALYSIS_TOOLS
    + EMBEDDED_TOOLS
)
TOOL_BY_KEY = {tool.key: tool for tool in ALL_TOOLS}


def tools_for_category(category):
    return [tool for tool in ALL_TOOLS if tool.category == category]


def category_counts():
    return {category: len(tools_for_category(category)) for category in CATEGORY_ORDER}


def tool_count():
    return len(ALL_TOOLS)


def search_tools(query):
    query = query.strip().lower()
    if not query:
        return []
    terms = [term for term in query.split() if term]
    results = []
    for tool in ALL_TOOLS:
        haystack = " ".join(
            [
                tool.title,
                tool.description,
                tool.formula,
                tool.category,
                " ".join(tool.keywords),
            ]
        ).lower()
        if all(term in haystack for term in terms):
            results.append(tool)
    return results


def category_title(category):
    return CATEGORY_INFO.get(category, {}).get("title", category.title())


__all__ = [
    "ALL_TOOLS",
    "TOOL_BY_KEY",
    "CATEGORY_ORDER",
    "CATEGORY_INFO",
    "RESISTOR_COLOR_HEX",
    "tools_for_category",
    "category_counts",
    "tool_count",
    "search_tools",
    "category_title",
]
