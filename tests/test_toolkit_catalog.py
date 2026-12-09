import math
import unittest

from calculators import CalculatorError
from toolkit.catalog import ALL_TOOLS, TOOL_BY_KEY
from toolkit.ui.tool_inputs import collect_tool_inputs


SAMPLES = {
    "ohms_law": {
        "raw": {"voltage": "12", "current": "2"},
        "units": {"voltage": "V", "current": "A"},
    },
    "power": {
        "raw": {"voltage": "230", "current": "10", "power_factor": "0.8"},
        "units": {"voltage": "V", "current": "A"},
        "choices": {"mode": "AC single phase"},
    },
    "voltage_divider": {
        "raw": {"vin": "12", "r1": "10", "r2": "4.7"},
        "units": {"vin": "V", "r1": "kΩ", "r2": "kΩ"},
    },
    "current_divider": {
        "raw": {"total": "3", "r1": "100", "r2": "200"},
        "units": {"total": "A", "r1": "Ω", "r2": "Ω"},
    },
    "led": {
        "raw": {"supply": "5", "forward_voltage": "2", "current": "20"},
        "units": {"supply": "V", "forward_voltage": "V", "current": "mA"},
    },
    "timer": {
        "raw": {"r1": "1", "r2": "10", "c": "10"},
        "units": {"r1": "kΩ", "r2": "kΩ", "c": "µF"},
    },
    "frequency_period": {
        "raw": {"frequency": "1000"},
        "units": {"frequency": "Hz"},
    },
    "unit_converter": {
        "raw": {"value": "1000"},
        "choices": {"quantity": "Voltage", "from_unit": "mV", "to_unit": "V"},
    },
    "resistors": {
        "raw": {"values": "100, 220, 330"},
        "units": {"values": "Ω"},
    },
    "capacitors": {
        "raw": {"values": "10, 22, 47"},
        "units": {"values": "µF"},
    },
    "network": {
        "raw": {"resistor_values": "100, 220, 330"},
        "units": {"resistor_values": "Ω"},
        "choices": {"component_type": "Resistors"},
    },
    "color_code": {
        "choices": {
            "band_count": "4 bands",
            "b1": "Brown",
            "b2": "Black",
            "multiplier": "Red",
            "tolerance": "Gold",
        },
    },
    "capacitor_code": {"raw": {"code": "104K"}},
    "rc_time": {
        "raw": {"r": "1", "c": "1"},
        "units": {"r": "kΩ", "c": "µF"},
    },
    "rl_time": {
        "raw": {"r": "100", "l": "100"},
        "units": {"r": "Ω", "l": "mH"},
    },
    "rlc_resonance": {
        "raw": {"l": "10", "c": "10", "r": "10"},
        "units": {"l": "mH", "c": "nF", "r": "Ω"},
    },
    "xc": {
        "raw": {"frequency": "60", "capacitance": "10"},
        "units": {"frequency": "Hz", "capacitance": "µF"},
    },
    "xl": {
        "raw": {"frequency": "60", "inductance": "100"},
        "units": {"frequency": "Hz", "inductance": "mH"},
    },
    "decibel": {
        "raw": {"reference": "1", "measured": "10"},
        "choices": {"mode": "Power ratio to dB"},
    },
}

SAMPLES.update({
    "zener": {
        "raw": {"vin": "12", "vz": "5.1", "load_current": "10", "zener_min_current": "5"},
        "units": {"vin": "V", "vz": "V", "load_current": "mA", "zener_min_current": "mA"},
    },
    "bjt_bias": {
        "raw": {"vcc": "12", "r1": "10", "r2": "2.2", "re": "1000", "rc": "1000"},
        "units": {"vcc": "V", "r1": "kΩ", "r2": "kΩ", "re": "Ω", "rc": "Ω"},
    },
    "mosfet_gate": {
        "raw": {"ciss": "1", "rise_time": "100", "drive_voltage": "10"},
        "units": {"ciss": "pF", "rise_time": "ns", "drive_voltage": "V"},
    },
    "transistor_base": {
        "raw": {"drive_voltage": "5", "collector_current": "100"},
        "units": {"drive_voltage": "V", "collector_current": "mA"},
    },
    "diode_series": {
        "raw": {"supply": "5", "forward_voltage": "2", "current": "20"},
        "units": {"supply": "V", "forward_voltage": "V", "current": "mA"},
    },
    "regulator": {
        "raw": {"vin": "12", "vout": "5", "load_current": "0.5", "dropout": "2"},
        "units": {"vin": "V", "vout": "V", "load_current": "A", "dropout": "V"},
    },
    "opamp_inverting": {
        "raw": {"vin": "1", "rin": "1", "rf": "10"},
        "units": {"vin": "V", "rin": "kΩ", "rf": "kΩ"},
    },
    "opamp_noninv": {
        "raw": {"vin": "1", "rin": "1", "rf": "10"},
        "units": {"vin": "V", "rin": "kΩ", "rf": "kΩ"},
    },
    "opamp_follower": {
        "raw": {"vin": "2.5"},
        "units": {"vin": "V"},
    },
    "opamp_summing": {
        "raw": {"v1": "1", "v2": "2", "v3": "3", "r1": "1", "r2": "1", "r3": "1", "rf": "10"},
        "units": {"v1": "V", "v2": "V", "v3": "V", "r1": "kΩ", "r2": "kΩ", "r3": "kΩ", "rf": "kΩ"},
    },
    "opamp_differential": {
        "raw": {"v1": "1", "v2": "3", "rin": "1", "rf": "10"},
        "units": {"v1": "V", "v2": "V", "rin": "kΩ", "rf": "kΩ"},
    },
    "opamp_gain": {
        "raw": {"vin": "1", "vout": "10"},
        "units": {"vin": "V", "vout": "V"},
    },
})

SAMPLES.update({
    "impedance": {
        "raw": {"r": "100", "l": "10", "c": "10", "frequency": "60"},
        "units": {"r": "Ω", "l": "mH", "c": "µF", "frequency": "Hz"},
    },
    "kvl": {
        "raw": {"values": "12, -5, -7"},
        "units": {"values": "V"},
    },
    "kcl": {
        "raw": {"values": "10, -4, -6"},
        "units": {"values": "mA"},
    },
    "thevenin": {
        "raw": {"voc": "12", "isc": "0.5"},
        "units": {"voc": "V", "isc": "A"},
    },
    "norton": {
        "raw": {"isc": "0.5", "rn": "24"},
        "units": {"isc": "A", "rn": "Ω"},
    },
    "star_delta": {
        "raw": {"ra": "10", "rb": "20", "rc": "30"},
        "units": {"ra": "Ω", "rb": "Ω", "rc": "Ω"},
    },
    "delta_star": {
        "raw": {"rab": "36.67", "rbc": "110", "rca": "55"},
        "units": {"rab": "Ω", "rbc": "Ω", "rca": "Ω"},
    },
    "voltage_drop": {
        "raw": {"current": "10", "length": "20", "area": "2.5", "supply_voltage": "24"},
        "units": {"current": "A", "length": "m", "area": "mm²", "supply_voltage": "V"},
    },
    "wire_size": {
        "raw": {"current": "10", "length": "20", "supply_voltage": "24", "max_drop_percent": "3"},
        "units": {"current": "A", "length": "m", "supply_voltage": "V"},
    },
    "battery_life": {
        "raw": {"capacity": "10", "load_current": "1000", "efficiency": "90", "depth": "80"},
        "units": {"capacity": "Ah", "load_current": "mA"},
    },
    "adc": {
        "raw": {"bits": "10", "vref": "5", "input_voltage": "2.5"},
        "units": {"vref": "V", "input_voltage": "V"},
    },
    "dac": {
        "raw": {"bits": "8", "vref": "5", "code": "128"},
        "units": {"vref": "V"},
    },
    "pwm_frequency": {
        "raw": {"clock": "16", "prescaler": "8", "period_register": "1000"},
        "units": {"clock": "MHz"},
    },
    "pwm_duty": {
        "raw": {"period": "1", "high_time": "0.25", "supply_voltage": "5"},
        "units": {"period": "ms", "high_time": "ms", "supply_voltage": "V"},
    },
    "timer_prescaler": {
        "raw": {"clock": "16", "desired_frequency": "1"},
        "units": {"clock": "MHz", "desired_frequency": "kHz"},
    },
    "uart_baud": {
        "raw": {"clock": "16", "baud": "9600"},
        "units": {"clock": "MHz"},
    },
    "i2c_address": {"raw": {"address": "0x3C"}},
    "logic_gate": {
        "choices": {"gate": "AND", "a": "1", "b": "1"},
    },
    "arduino_led": {
        "raw": {"forward_voltage": "2", "current": "20", "supply": "5"},
        "units": {"forward_voltage": "V", "current": "mA", "supply": "V"},
    },
    "base_converter": {
        "raw": {"value": "FF"},
        "choices": {"base": "Hexadecimal"},
    },
    "bitwise": {
        "raw": {"a": "5", "b": "3"},
        "choices": {"operation": "AND"},
    },
    "clock_converter": {
        "raw": {"frequency": "16"},
        "units": {"frequency": "MHz"},
    },
})


def build_inputs(tool_key):
    sample = SAMPLES[tool_key]
    tool = TOOL_BY_KEY[tool_key]
    return collect_tool_inputs(
        tool,
        sample.get("raw", {}),
        sample.get("units", {}),
        sample.get("choices", {}),
    )


class CatalogCoverageTests(unittest.TestCase):
    def test_samples_cover_every_calculator(self):
        calculator_keys = {tool.key for tool in ALL_TOOLS if tool.kind == "calculator"}
        self.assertEqual(set(SAMPLES), calculator_keys)

    def test_every_calculator_wrapper_runs_with_units(self):
        for tool in ALL_TOOLS:
            if tool.kind != "calculator":
                continue
            with self.subTest(tool=tool.key):
                inputs, display_inputs = build_inputs(tool.key)
                result = tool.calculate(inputs, {"source": "test"})
                self.assertTrue(result.summary)
                self.assertTrue(result.rows)
                self.assertTrue(result.steps)
                self.assertTrue(display_inputs)

    def test_known_ohms_law_result(self):
        inputs, _display = build_inputs("ohms_law")
        result = TOOL_BY_KEY["ohms_law"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["voltage"], 12)
        self.assertAlmostEqual(result.values["current"], 2)
        self.assertAlmostEqual(result.values["resistance"], 6)
        self.assertAlmostEqual(result.values["power"], 24)

    def test_known_divider_results(self):
        inputs, _display = build_inputs("voltage_divider")
        result = TOOL_BY_KEY["voltage_divider"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["vout"], 12 * 4700 / 14700)

        inputs, _display = build_inputs("current_divider")
        result = TOOL_BY_KEY["current_divider"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["i1"], 2.0)
        self.assertAlmostEqual(result.values["i2"], 1.0)

    def test_known_passive_results(self):
        inputs, _display = build_inputs("unit_converter")
        result = TOOL_BY_KEY["unit_converter"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["result"], 1.0)

        inputs, _display = build_inputs("color_code")
        result = TOOL_BY_KEY["color_code"].calculate(inputs, {})
        self.assertIn("1 kΩ", result.values["value_text"])

        inputs, _display = build_inputs("decibel")
        result = TOOL_BY_KEY["decibel"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["db"], 10.0)

    def test_known_opamp_results(self):
        expected = {
            "opamp_inverting": ("gain", -10),
            "opamp_noninv": ("gain", 11),
            "opamp_follower": ("output", 2.5),
            "opamp_summing": ("output", -60),
            "opamp_differential": ("gain", 10),
            "opamp_gain": ("gain", 10),
        }
        for key, (field, value) in expected.items():
            with self.subTest(tool=key):
                inputs, _display = build_inputs(key)
                result = TOOL_BY_KEY[key].calculate(inputs, {})
                self.assertAlmostEqual(result.values[field], value)

    def test_known_embedded_results(self):
        inputs, _display = build_inputs("adc")
        result = TOOL_BY_KEY["adc"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["lsb"], 5 / 1024)

        inputs, _display = build_inputs("dac")
        result = TOOL_BY_KEY["dac"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["output"], 2.5)

        inputs, _display = build_inputs("base_converter")
        result = TOOL_BY_KEY["base_converter"].calculate(inputs, {})
        self.assertEqual(result.values["decimal"], 255)

        inputs, _display = build_inputs("bitwise")
        result = TOOL_BY_KEY["bitwise"].calculate(inputs, {})
        self.assertEqual(result.values["decimal"], 1)

        inputs, _display = build_inputs("clock_converter")
        result = TOOL_BY_KEY["clock_converter"].calculate(inputs, {})
        self.assertAlmostEqual(result.values["period"], 1 / 16e6)


class ToolInputTests(unittest.TestCase):
    def test_optional_blank_fields_are_omitted(self):
        inputs, display = build_inputs("ohms_law")
        self.assertEqual(set(inputs), {"voltage", "current"})
        self.assertEqual(set(display), {"Voltage", "Current"})

    def test_hidden_fields_are_not_required(self):
        tool = TOOL_BY_KEY["voltage_divider"]
        inputs, _display = collect_tool_inputs(
            tool,
            {"vin": "12", "r1": "10", "vout_target": "5"},
            {"vin": "V", "r1": "kΩ", "vout_target": "V"},
            {"mode": "Find R2"},
        )
        self.assertNotIn("r2", inputs)
        self.assertAlmostEqual(inputs["vout_target"], 5)

    def test_units_are_converted_to_si(self):
        inputs, _display = build_inputs("timer")
        self.assertAlmostEqual(inputs["r1"], 1000)
        self.assertAlmostEqual(inputs["r2"], 10_000)
        self.assertAlmostEqual(inputs["c"], 10e-6)

    def test_signed_lists_are_preserved(self):
        inputs, _display = build_inputs("kvl")
        self.assertEqual(inputs["values"], [12.0, -5.0, -7.0])

    def test_unit_converter_keeps_display_value(self):
        inputs, _display = build_inputs("unit_converter")
        self.assertEqual(inputs["value"], 1000)
        self.assertEqual(inputs["from_unit"], "mV")
        self.assertEqual(inputs["to_unit"], "V")

    def test_missing_required_value_is_rejected(self):
        tool = TOOL_BY_KEY["current_divider"]
        with self.assertRaises(CalculatorError):
            collect_tool_inputs(
                tool,
                {"total": "3", "r1": "100"},
                {"total": "A", "r1": "Ω"},
                {},
            )

    def test_non_numeric_value_is_rejected(self):
        tool = TOOL_BY_KEY["resistors"]
        with self.assertRaises(CalculatorError):
            collect_tool_inputs(tool, {"values": "abc"}, {"values": "Ω"}, {})

    def test_invalid_unit_is_rejected(self):
        tool = TOOL_BY_KEY["rc_time"]
        with self.assertRaises(CalculatorError):
            collect_tool_inputs(
                tool,
                {"r": "1", "c": "1"},
                {"r": "not-a-unit", "c": "µF"},
                {},
            )


if __name__ == "__main__":
    unittest.main()
