"""Embedded systems, data conversion, and digital logic formulas."""

import math

from calculators import CalculatorError
from toolkit.units import nearest_standard_resistance


def _positive(value, label):
    if value <= 0:
        raise CalculatorError(f"{label} must be greater than zero.")


def adc_resolution(bits, reference_voltage, input_voltage=None):
    """Calculate ADC step size, code, and quantization error."""
    if not isinstance(bits, int):
        raise CalculatorError("ADC bits must be a whole number.")
    if not 1 <= bits <= 32:
        raise CalculatorError("ADC bits must be between 1 and 32.")
    _positive(reference_voltage, "Reference voltage")
    levels = 2**bits
    lsb = reference_voltage / levels
    maximum_code = levels - 1
    maximum_input = maximum_code * lsb

    code = None
    reconstructed = None
    if input_voltage is not None:
        if input_voltage < 0 or input_voltage > reference_voltage:
            raise CalculatorError("Input voltage must be between 0 V and VREF.")
        code = min(maximum_code, int(input_voltage / lsb))
        reconstructed = code * lsb

    return {
        "levels": levels,
        "lsb": lsb,
        "maximum_code": maximum_code,
        "maximum_input": maximum_input,
        "quantization_error": lsb / 2,
        "code": code,
        "reconstructed": reconstructed,
    }


def dac_resolution(bits, reference_voltage, code):
    """Calculate DAC output using Vout = VREF * code / 2^bits."""
    if not isinstance(bits, int):
        raise CalculatorError("DAC bits must be a whole number.")
    if not isinstance(code, int):
        raise CalculatorError("DAC code must be a whole number.")
    if not 1 <= bits <= 32:
        raise CalculatorError("DAC bits must be between 1 and 32.")
    _positive(reference_voltage, "Reference voltage")
    maximum_code = 2**bits - 1
    if not 0 <= code <= maximum_code:
        raise CalculatorError(f"Code must be between 0 and {maximum_code}.")
    output = reference_voltage * code / 2**bits
    lsb = reference_voltage / 2**bits
    return {
        "output": output,
        "lsb": lsb,
        "maximum_code": maximum_code,
        "full_scale": reference_voltage * maximum_code / 2**bits,
    }


def pwm_frequency(clock, prescaler, period_register):
    """Calculate timer PWM frequency from clock, prescaler, and ARR."""
    if isinstance(prescaler, float) and not prescaler.is_integer():
        raise CalculatorError("Prescaler must be a whole number.")
    if isinstance(period_register, float) and not period_register.is_integer():
        raise CalculatorError("Period register must be a whole number.")
    prescaler = int(prescaler)
    period_register = int(period_register)
    _positive(clock, "Timer clock")
    if prescaler < 1:
        raise CalculatorError("Prescaler must be at least 1.")
    if period_register < 1:
        raise CalculatorError("Period register must be at least 1.")
    frequency = clock / (prescaler * period_register)
    return {
        "frequency": frequency,
        "period": 1 / frequency,
        "ticks": prescaler * period_register,
    }


def pwm_duty(period, high_time, supply_voltage=None):
    """Calculate duty cycle and average voltage."""
    _positive(period, "Period")
    if high_time < 0:
        raise CalculatorError("High time cannot be negative.")
    if high_time > period:
        raise CalculatorError("High time cannot exceed the period.")
    if supply_voltage is not None:
        _positive(supply_voltage, "Supply voltage")

    duty = high_time / period * 100
    average = supply_voltage * duty / 100 if supply_voltage is not None else None
    return {
        "duty": duty,
        "average_voltage": average,
        "low_time": period - high_time,
    }


def timer_prescaler(clock, desired_frequency, bits):
    """Find a prescaler and ARR pair for a target timer frequency."""
    _positive(clock, "Timer clock")
    _positive(desired_frequency, "Desired frequency")
    if not isinstance(bits, int):
        raise CalculatorError("Timer resolution must be a whole number.")
    if not 8 <= bits <= 32:
        raise CalculatorError("Timer resolution must be between 8 and 32 bits.")

    maximum_ticks = 2**bits
    best = None
    for prescaler in range(1, 65537):
        ticks = round(clock / (prescaler * desired_frequency))
        if ticks < 1 or ticks > maximum_ticks:
            continue
        actual = clock / (prescaler * ticks)
        error = abs(actual - desired_frequency) / desired_frequency * 100
        candidate = (error, prescaler, ticks, actual)
        if best is None or candidate[0] < best[0]:
            best = candidate
        if error < 1e-10:
            break

    if best is None:
        raise CalculatorError("No prescaler/ARR combination fits the selected resolution.")

    error, prescaler, ticks, actual = best
    return {
        "prescaler": prescaler,
        "arr": ticks - 1,
        "ticks": ticks,
        "actual": actual,
        "error": error,
    }


def uart_baud(clock, desired_baud, oversampling):
    """Calculate a generic integer clock divider for UART baud generation."""
    _positive(clock, "UART clock")
    _positive(desired_baud, "Desired baud rate")
    if oversampling not in (8, 16):
        raise CalculatorError("Oversampling must be 8 or 16.")

    divider = clock / (oversampling * desired_baud)
    if divider < 1:
        raise CalculatorError("Clock is too slow for the requested baud rate.")
    rounded = int(round(divider))
    if rounded > 65535:
        raise CalculatorError("Required divider exceeds the 16-bit reference range.")
    actual = clock / (oversampling * rounded)
    error = (actual - desired_baud) / desired_baud * 100
    return {
        "divider": divider,
        "rounded_divider": rounded,
        "actual_baud": actual,
        "error": error,
    }


def i2c_addresses(address):
    """Convert a seven-bit I2C address to write/read byte addresses."""
    if not isinstance(address, int):
        raise CalculatorError("I2C address must be a whole number.")
    if not 0 <= address <= 127:
        raise CalculatorError("I2C address must be between 0x00 and 0x7F.")
    write = address << 1
    read = write | 1
    reserved = 0x00 <= address <= 0x07 or 0x78 <= address <= 0x7F
    return {
        "seven_bit": address,
        "write": write,
        "read": read,
        "reserved": reserved,
    }


def logic_gate(a, b, gate):
    """Evaluate a two-input logic gate; NOT uses input A."""
    if a not in (0, 1) or b not in (0, 1):
        raise CalculatorError("Logic inputs must be 0 or 1.")
    operations = {
        "AND": lambda: a & b,
        "OR": lambda: a | b,
        "NAND": lambda: 1 - (a & b),
        "NOR": lambda: 1 - (a | b),
        "XOR": lambda: a ^ b,
        "XNOR": lambda: 1 - (a ^ b),
        "NOT A": lambda: 1 - a,
    }
    if gate not in operations:
        raise CalculatorError("Choose a supported logic gate.")
    return {"output": operations[gate]()}


def base_converter(text, base_name):
    """Convert a non-negative integer between common bases."""
    bases = {"Binary": 2, "Octal": 8, "Decimal": 10, "Hexadecimal": 16}
    if base_name not in bases:
        raise CalculatorError("Choose a valid input base.")
    if not text.strip():
        raise CalculatorError("Value is required.")
    try:
        value = int(text.strip(), bases[base_name])
    except ValueError:
        raise CalculatorError(f"'{text}' is not a valid {base_name.lower()} value.") from None
    if value < 0:
        raise CalculatorError("Value cannot be negative.")
    return {
        "decimal": value,
        "binary": format(value, "b"),
        "octal": format(value, "o"),
        "hexadecimal": format(value, "X"),
    }


def bitwise_operation(a, b, operation):
    """Perform common bitwise operations on non-negative integers."""
    if not isinstance(a, int) or not isinstance(b, int):
        raise CalculatorError("Bitwise inputs must be whole numbers.")
    if a < 0 or b < 0:
        raise CalculatorError("Bitwise inputs cannot be negative.")
    if operation == "AND":
        result = a & b
    elif operation == "OR":
        result = a | b
    elif operation == "XOR":
        result = a ^ b
    elif operation == "NOT A":
        result = ~a
    elif operation == "Shift left":
        if b > 63:
            raise CalculatorError("Shift count must be 63 or less.")
        result = a << b
    elif operation == "Shift right":
        if b > 63:
            raise CalculatorError("Shift count must be 63 or less.")
        result = a >> b
    else:
        raise CalculatorError("Choose a supported bitwise operation.")

    width = max(8, result.bit_length() if result >= 0 else 8)
    return {
        "decimal": result,
        "hex": format(result & ((1 << width) - 1), "X"),
        "binary": format(result & ((1 << width) - 1), f"0{width}b"),
        "width": width,
    }


def clock_conversion(frequency_hz):
    """Return clock values and period in common units."""
    _positive(frequency_hz, "Clock frequency")
    return {
        "hz": frequency_hz,
        "khz": frequency_hz / 1e3,
        "mhz": frequency_hz / 1e6,
        "ghz": frequency_hz / 1e9,
        "period": 1 / frequency_hz,
    }


def arduino_led_resistor(forward_voltage, current, supply_voltage=5.0, series="E24"):
    """Choose a standard LED series resistor for an Arduino-style 5 V output."""
    _positive(supply_voltage, "Supply voltage")
    _positive(current, "LED current")
    if forward_voltage < 0:
        raise CalculatorError("Forward voltage cannot be negative.")
    if supply_voltage <= forward_voltage:
        raise CalculatorError("Supply voltage must be greater than LED forward voltage.")
    required = (supply_voltage - forward_voltage) / current
    selected = nearest_standard_resistance(required, series, direction="up")
    actual_current = (supply_voltage - forward_voltage) / selected
    power = actual_current**2 * selected
    return {
        "required": required,
        "selected": selected,
        "actual_current": actual_current,
        "power": power,
    }
