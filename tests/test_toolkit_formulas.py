import math
import unittest

from calculators import CalculatorError
from toolkit.formulas import analysis, embedded, opamp, passive, semiconductor
from toolkit.units import (
    nearest_standard_resistance,
    next_standard_wire_area,
    to_base,
)


class PassiveFormulaTests(unittest.TestCase):
    def test_rc_time_constant(self):
        result = passive.rc_time_constant(1000, 1e-6)
        self.assertAlmostEqual(result["tau"], 0.001)
        self.assertAlmostEqual(result["cutoff"], 1 / (2 * math.pi * 0.001))
        self.assertAlmostEqual(result["settle"], 0.005)

    def test_rl_time_constant(self):
        result = passive.rl_time_constant(100, 0.1)
        self.assertAlmostEqual(result["tau"], 0.001)
        self.assertAlmostEqual(result["cutoff"], 100 / (2 * math.pi * 0.1))

    def test_rlc_resonance(self):
        result = passive.rlc_resonance(0.01, 1e-6, 10)
        self.assertAlmostEqual(result["frequency"], 1 / (2 * math.pi * math.sqrt(1e-8)))
        self.assertAlmostEqual(result["quality"], 10)
        self.assertAlmostEqual(result["bandwidth"], result["frequency"] / 10)

    def test_network_equivalent(self):
        resistors = passive.network_equivalent([100, 200, 300], "Resistors")
        self.assertAlmostEqual(resistors["series"], 600)
        self.assertAlmostEqual(resistors["parallel"], 1 / (1 / 100 + 1 / 200 + 1 / 300))

        capacitors = passive.network_equivalent([10e-6, 20e-6, 30e-6], "Capacitors")
        self.assertAlmostEqual(capacitors["parallel"], 60e-6)
        self.assertAlmostEqual(
            capacitors["series"], 1 / (1 / 10e-6 + 1 / 20e-6 + 1 / 30e-6)
        )

    def test_capacitor_code(self):
        result = passive.decode_capacitor_code("104K")
        self.assertEqual(result["picofarads"], 100000)
        self.assertAlmostEqual(result["nanofarads"], 100)
        self.assertAlmostEqual(result["microfarads"], 0.1)
        self.assertEqual(result["tolerance_letter"], "K")

        result = passive.decode_capacitor_code("223J")
        self.assertEqual(result["picofarads"], 22000)
        self.assertAlmostEqual(result["nanofarads"], 22)
        self.assertAlmostEqual(result["microfarads"], 0.022)

    def test_capacitor_code_invalid(self):
        with self.assertRaises(CalculatorError):
            passive.decode_capacitor_code("12")
        with self.assertRaises(CalculatorError):
            passive.decode_capacitor_code("104Q")

    def test_reactance_and_frequency(self):
        self.assertAlmostEqual(
            passive.capacitive_reactance(60, 10e-6), 1 / (2 * math.pi * 60 * 10e-6)
        )
        self.assertAlmostEqual(
            passive.inductive_reactance(60, 0.1), 2 * math.pi * 60 * 0.1
        )
        self.assertAlmostEqual(
            passive.frequency_period(1000, "Frequency to period")["period"], 0.001
        )
        self.assertAlmostEqual(
            passive.frequency_period(0.001, "Period to frequency")["frequency"], 1000
        )

    def test_power(self):
        dc = passive.power_calculator("DC", 12, 2)
        self.assertAlmostEqual(dc["real"], 24)
        self.assertAlmostEqual(dc["apparent"], 24)
        self.assertAlmostEqual(dc["reactive"], 0)

        ac = passive.power_calculator("AC single phase", 230, 10, 0.8)
        self.assertAlmostEqual(ac["real"], 1840)
        self.assertAlmostEqual(ac["apparent"], 2300)
        self.assertAlmostEqual(ac["reactive"], 1380)

    def test_decibel(self):
        self.assertAlmostEqual(
            passive.decibel_calculator("Power ratio to dB", 1, 10)["db"], 10
        )
        self.assertAlmostEqual(
            passive.decibel_calculator("Voltage ratio to dB", 1, 10)["db"], 20
        )
        self.assertAlmostEqual(
            passive.decibel_calculator("Power (W) to dBm", 1)["dbm"], 30
        )
        self.assertAlmostEqual(
            passive.decibel_calculator("dBm to power (W)", 30)["power"], 1
        )

    def test_resistor_bands(self):
        three = passive.resistor_bands_decode(["Brown", "Black", "Red"])
        self.assertEqual(three["resistance"], 1000)
        self.assertIsNone(three["tolerance"])

        four = passive.resistor_bands_decode(["Brown", "Black", "Red", "Gold"])
        self.assertEqual(four["resistance"], 1000)
        self.assertAlmostEqual(four["tolerance"], 5.0)

        five = passive.resistor_bands_decode(
            ["Brown", "Black", "Black", "Brown", "Brown"]
        )
        self.assertEqual(five["resistance"], 1000)
        self.assertAlmostEqual(five["tolerance"], 1.0)

        six = passive.resistor_bands_decode(
            ["Brown", "Black", "Black", "Brown", "Brown", "Red"]
        )
        self.assertEqual(six["resistance"], 1000)
        self.assertEqual(six["temperature"], 50)

    def test_resistor_bands_invalid(self):
        with self.assertRaises(CalculatorError):
            passive.resistor_bands_decode(["Brown", "Black"])
        with self.assertRaises(CalculatorError):
            passive.resistor_bands_decode(["Brown", "Black", "Red", "Pink"])


class SemiconductorFormulaTests(unittest.TestCase):
    def test_zener(self):
        result = semiconductor.zener_series_circuit(12, 5, 0.01, 0.005)
        self.assertAlmostEqual(result["resistance"], 7 / 0.015)
        self.assertAlmostEqual(result["resistor_power"], 49 / (7 / 0.015))
        self.assertAlmostEqual(result["zener_current"], 0.015)
        self.assertAlmostEqual(result["zener_power"], 0.075)

    def test_bjt_bias(self):
        result = semiconductor.bjt_voltage_divider_bias(
            12, 10000, 2200, 1000, 2200, 100, 0.7
        )
        self.assertAlmostEqual(result["base_voltage"], 12 * 2200 / 12200)
        self.assertAlmostEqual(
            result["emitter_voltage"], 12 * 2200 / 12200 - 0.7
        )
        self.assertAlmostEqual(
            result["emitter_current"], (12 * 2200 / 12200 - 0.7) / 1000
        )
        self.assertAlmostEqual(result["base_current"], result["emitter_current"] / 101)

    def test_mosfet_gate(self):
        result = semiconductor.mosfet_gate_resistor(1e-9, 100e-9, 10)
        self.assertAlmostEqual(result["resistance"], 45.4545454545)
        self.assertAlmostEqual(result["peak_current"], 0.22)

    def test_transistor_base(self):
        result = semiconductor.transistor_base_resistor(5, 0.7, 0.1, 100, 2)
        self.assertAlmostEqual(result["base_current"], 0.002)
        self.assertAlmostEqual(result["resistance"], 2150)
        self.assertAlmostEqual(result["power"], 0.0086)

    def test_diode_series(self):
        result = semiconductor.diode_series_resistor(5, 2, 0.02)
        self.assertAlmostEqual(result["resistance"], 150)
        self.assertAlmostEqual(result["power"], 0.06)

    def test_regulator(self):
        result = semiconductor.voltage_regulator(12, 5, 0.5, 2)
        self.assertAlmostEqual(result["dissipation"], 3.5)
        self.assertAlmostEqual(result["efficiency"], 41.6666666667)
        self.assertAlmostEqual(result["minimum_input"], 7)
        self.assertAlmostEqual(result["margin"], 5)


class OpAmpFormulaTests(unittest.TestCase):
    def test_inverting(self):
        result = opamp.inverting_amplifier(1, 1000, 10000)
        self.assertAlmostEqual(result["gain"], -10)
        self.assertAlmostEqual(result["output"], -10)

    def test_non_inverting(self):
        result = opamp.non_inverting_amplifier(1, 1000, 10000)
        self.assertAlmostEqual(result["gain"], 11)
        self.assertAlmostEqual(result["output"], 11)

    def test_follower(self):
        result = opamp.voltage_follower(2.5)
        self.assertAlmostEqual(result["gain"], 1)
        self.assertAlmostEqual(result["output"], 2.5)

    def test_summing(self):
        result = opamp.summing_amplifier(1, 2, 3, 1000, 1000, 1000, 10000)
        self.assertAlmostEqual(result["output"], -60)

    def test_differential(self):
        result = opamp.differential_amplifier(1, 3, 1000, 10000)
        self.assertAlmostEqual(result["gain"], 10)
        self.assertAlmostEqual(result["output"], 20)

    def test_gain(self):
        result = opamp.voltage_gain(1, 10)
        self.assertAlmostEqual(result["gain"], 10)
        self.assertAlmostEqual(result["db"], 20)
        self.assertFalse(result["inverted"])
        with self.assertRaises(CalculatorError):
            opamp.voltage_gain(0, 5)


class AnalysisFormulaTests(unittest.TestCase):
    def test_signed_sum(self):
        self.assertAlmostEqual(analysis.signed_sum([5, -3, 2]), 4)
        with self.assertRaises(CalculatorError):
            analysis.signed_sum([1])

    def test_thevenin_and_norton(self):
        thevenin = analysis.thevenin(12, 0.5)
        self.assertAlmostEqual(thevenin["resistance"], 24)
        self.assertAlmostEqual(thevenin["max_power"], 1.5)
        self.assertAlmostEqual(thevenin["load_current"], 0.25)

        norton = analysis.norton(0.5, 24)
        self.assertAlmostEqual(norton["voltage"], 12)
        self.assertAlmostEqual(norton["max_power"], 1.5)

    def test_star_delta(self):
        delta = analysis.star_to_delta(10, 20, 30)
        self.assertAlmostEqual(delta["rab"], 36.6666666667)
        self.assertAlmostEqual(delta["rbc"], 110)
        self.assertAlmostEqual(delta["rca"], 55)

        star = analysis.delta_to_star(delta["rab"], delta["rbc"], delta["rca"])
        self.assertAlmostEqual(star["ra"], 10)
        self.assertAlmostEqual(star["rb"], 20)
        self.assertAlmostEqual(star["rc"], 30)

    def test_voltage_drop(self):
        result = analysis.voltage_drop(10, 20, 2.5e-6, 1.724e-8, 24)
        expected_resistance = 2 * 1.724e-8 * 20 / 2.5e-6
        self.assertAlmostEqual(result["resistance"], expected_resistance)
        self.assertAlmostEqual(result["drop"], 10 * expected_resistance)
        self.assertAlmostEqual(
            result["percent"], 10 * expected_resistance / 24 * 100
        )
        self.assertAlmostEqual(result["loss"], 100 * expected_resistance)

    def test_wire_area(self):
        result = analysis.wire_area(10, 20, 24, 3, 1.724e-8)
        self.assertAlmostEqual(result["maximum_drop"], 0.72)
        self.assertAlmostEqual(
            result["area_mm2"], 2 * 1.724e-8 * 20 * 10 / 0.72 * 1e6
        )
        self.assertEqual(next_standard_wire_area(result["area_mm2"]), 10)

    def test_battery(self):
        result = analysis.battery_life(10, 1, 90, 80)
        self.assertAlmostEqual(result["usable_capacity"], 7.2)
        self.assertAlmostEqual(result["hours"], 7.2)
        self.assertAlmostEqual(result["days"], 0.3)


class EmbeddedFormulaTests(unittest.TestCase):
    def test_adc(self):
        result = embedded.adc_resolution(10, 5, 2.5)
        self.assertEqual(result["levels"], 1024)
        self.assertEqual(result["maximum_code"], 1023)
        self.assertAlmostEqual(result["lsb"], 5 / 1024)
        self.assertAlmostEqual(result["maximum_input"], 1023 * 5 / 1024)
        self.assertEqual(result["code"], 512)
        self.assertAlmostEqual(result["reconstructed"], 2.5)

    def test_adc_full_scale(self):
        result = embedded.adc_resolution(10, 5, 5)
        self.assertEqual(result["code"], 1023)
        self.assertAlmostEqual(result["reconstructed"], 1023 * 5 / 1024)

    def test_dac(self):
        result = embedded.dac_resolution(8, 5, 128)
        self.assertAlmostEqual(result["output"], 2.5)
        self.assertAlmostEqual(result["lsb"], 5 / 256)
        self.assertEqual(result["maximum_code"], 255)
        self.assertAlmostEqual(result["full_scale"], 255 * 5 / 256)

    def test_pwm(self):
        result = embedded.pwm_frequency(16e6, 8, 1000)
        self.assertAlmostEqual(result["frequency"], 2000)
        self.assertAlmostEqual(result["period"], 0.0005)
        self.assertEqual(result["ticks"], 8000)

        duty = embedded.pwm_duty(0.001, 0.00025, 5)
        self.assertAlmostEqual(duty["duty"], 25)
        self.assertAlmostEqual(duty["average_voltage"], 1.25)
        self.assertAlmostEqual(duty["low_time"], 0.00075)

    def test_timer_prescaler(self):
        result = embedded.timer_prescaler(16e6, 1000, 16)
        self.assertAlmostEqual(result["actual"], 1000)
        self.assertAlmostEqual(result["error"], 0)
        self.assertEqual(result["arr"], result["ticks"] - 1)

    def test_uart(self):
        result = embedded.uart_baud(16e6, 9600, 16)
        self.assertAlmostEqual(result["divider"], 104.1666666667)
        self.assertEqual(result["rounded_divider"], 104)
        self.assertAlmostEqual(result["actual_baud"], 9615.3846153846)

    def test_i2c(self):
        result = embedded.i2c_addresses(0x3C)
        self.assertEqual(result["write"], 0x78)
        self.assertEqual(result["read"], 0x79)
        self.assertFalse(result["reserved"])
        self.assertTrue(embedded.i2c_addresses(0x00)["reserved"])

    def test_logic(self):
        self.assertEqual(embedded.logic_gate(1, 0, "AND")["output"], 0)
        self.assertEqual(embedded.logic_gate(1, 0, "OR")["output"], 1)
        self.assertEqual(embedded.logic_gate(1, 0, "XOR")["output"], 1)
        self.assertEqual(embedded.logic_gate(1, 0, "NAND")["output"], 1)
        self.assertEqual(embedded.logic_gate(1, 0, "NOT A")["output"], 0)

    def test_base_converter(self):
        result = embedded.base_converter("FF", "Hexadecimal")
        self.assertEqual(result["decimal"], 255)
        self.assertEqual(result["binary"], "11111111")
        self.assertEqual(result["octal"], "377")
        self.assertEqual(result["hexadecimal"], "FF")

    def test_bitwise(self):
        result = embedded.bitwise_operation(5, 3, "AND")
        self.assertEqual(result["decimal"], 1)
        self.assertEqual(result["binary"], "00000001")
        self.assertEqual(embedded.bitwise_operation(5, 3, "Shift left")["decimal"], 40)
        not_result = embedded.bitwise_operation(5, 0, "NOT A")
        self.assertEqual(not_result["decimal"], -6)
        self.assertEqual(not_result["hex"], "FA")
        self.assertEqual(not_result["binary"], "11111010")

    def test_clock_conversion(self):
        result = embedded.clock_conversion(16e6)
        self.assertAlmostEqual(result["khz"], 16000)
        self.assertAlmostEqual(result["mhz"], 16)
        self.assertAlmostEqual(result["ghz"], 0.016)
        self.assertAlmostEqual(result["period"], 6.25e-8)

    def test_arduino_led(self):
        result = embedded.arduino_led_resistor(2, 0.02, 5, "E24")
        self.assertAlmostEqual(result["required"], 150)
        self.assertEqual(result["selected"], 150)
        self.assertAlmostEqual(result["actual_current"], 0.02)
        self.assertAlmostEqual(result["power"], 0.06)


class UnitHelperTests(unittest.TestCase):
    def test_to_base(self):
        self.assertAlmostEqual(to_base(1, "k\u03a9"), 1000)
        self.assertAlmostEqual(to_base(1, "\u00b5F"), 1e-6)
        self.assertAlmostEqual(to_base(1, "mA"), 0.001)

    def test_standard_values(self):
        self.assertAlmostEqual(nearest_standard_resistance(140, "E24", "up"), 150)
        self.assertAlmostEqual(nearest_standard_resistance(140, "E24", "down"), 130)
        self.assertEqual(next_standard_wire_area(9.58), 10)


if __name__ == "__main__":
    unittest.main()
