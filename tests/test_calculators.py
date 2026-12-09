import math
import unittest

from calculators import (
    CalculatorError,
    combine_capacitors,
    combine_resistors,
    current_divider,
    format_engineering,
    impedance,
    led_resistor,
    ohms_law,
    resistor_color_code,
    timer_555,
    voltage_divider,
    voltage_divider_for_r2,
)


class OhmLawTests(unittest.TestCase):
    def test_voltage_and_current(self):
        result = ohms_law(voltage=12, current=0.5)
        self.assertAlmostEqual(result["resistance"], 24)
        self.assertAlmostEqual(result["power"], 6)

    def test_voltage_and_resistance(self):
        result = ohms_law(voltage=10, resistance=100)
        self.assertAlmostEqual(result["current"], 0.1)
        self.assertAlmostEqual(result["power"], 1)

    def test_current_and_power(self):
        result = ohms_law(current=2, power=20)
        self.assertAlmostEqual(result["voltage"], 10)
        self.assertAlmostEqual(result["resistance"], 5)

    def test_resistance_and_power(self):
        result = ohms_law(resistance=8, power=32)
        self.assertAlmostEqual(result["current"], 2)
        self.assertAlmostEqual(result["voltage"], 16)

    def test_requires_exactly_two_values(self):
        with self.assertRaises(CalculatorError):
            ohms_law(voltage=5)
        with self.assertRaises(CalculatorError):
            ohms_law(voltage=5, current=1, resistance=5)


class PassiveComponentTests(unittest.TestCase):
    def test_resistors(self):
        result = combine_resistors([100, 200, 300])
        self.assertAlmostEqual(result["series"], 600)
        self.assertAlmostEqual(result["parallel"], 1 / (1 / 100 + 1 / 200 + 1 / 300))

    def test_capacitors(self):
        result = combine_capacitors([10e-6, 20e-6, 30e-6])
        self.assertAlmostEqual(result["parallel"], 60e-6)
        self.assertAlmostEqual(result["series"], 1 / (1 / 10e-6 + 1 / 20e-6 + 1 / 30e-6))


class AcAndDividerTests(unittest.TestCase):
    def test_impedance(self):
        result = impedance(
            resistance=100,
            inductance=0.1,
            capacitance=10e-6,
            frequency=60,
        )
        expected_xl = 2 * math.pi * 60 * 0.1
        expected_xc = 1 / (2 * math.pi * 60 * 10e-6)
        expected_z = math.sqrt(100**2 + (expected_xl - expected_xc) ** 2)
        self.assertAlmostEqual(result["xl"], expected_xl)
        self.assertAlmostEqual(result["xc"], expected_xc)
        self.assertAlmostEqual(result["z"], expected_z)

    def test_voltage_divider(self):
        self.assertAlmostEqual(voltage_divider(12, 1000, 2000), 8)
        self.assertAlmostEqual(voltage_divider_for_r2(12, 1000, 5), 1000 * 5 / 7)

    def test_current_divider(self):
        result = current_divider(3, 100, 200)
        self.assertAlmostEqual(result["i1"], 2)
        self.assertAlmostEqual(result["i2"], 1)
        self.assertAlmostEqual(result["total"], 3)


class ComponentAndTimingTests(unittest.TestCase):
    def test_led_resistor(self):
        result = led_resistor(5, 2, 0.02)
        self.assertAlmostEqual(result["resistance"], 150)
        self.assertAlmostEqual(result["power"], 0.06)
        self.assertAlmostEqual(result["recommended_power"], 0.12)

    def test_resistor_color_code(self):
        self.assertEqual(resistor_color_code("Brown", "Black", "Red"), 1000)
        self.assertEqual(resistor_color_code("Red", "Red", "Gold"), 2.2)

    def test_555_timer(self):
        result = timer_555(1000, 2000, 10e-6)
        self.assertAlmostEqual(result["on_time"], 0.693 * 3000 * 10e-6)
        self.assertAlmostEqual(result["off_time"], 0.693 * 2000 * 10e-6)
        self.assertAlmostEqual(result["frequency"], 1 / (result["on_time"] + result["off_time"]))
        self.assertAlmostEqual(result["duty_cycle"], result["on_time"] / (result["on_time"] + result["off_time"]) * 100)


class FormattingTests(unittest.TestCase):
    def test_engineering_prefixes(self):
        self.assertEqual(format_engineering(1000, "Ω"), "1 kΩ")
        self.assertEqual(format_engineering(0.00001, "F"), "10 µF")
        self.assertEqual(format_engineering(50, "%"), "50.00 %")


if __name__ == "__main__":
    unittest.main()
