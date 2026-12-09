import math


def ohms_law():
    print("Enter any two values: V, I, R, P")

    values = {}

    for name in ["V", "I", "R", "P"]:
        x = input(f"{name}: ")
        if x.strip():
            values[name] = float(x)

    if len(values) != 2:
        print("Enter exactly two values")
        return

    try:
        if "V" in values and "I" in values:
            v, i = values["V"], values["I"]
            r = v / i
            p = v * i

        elif "V" in values and "R" in values:
            v, r = values["V"], values["R"]
            i = v / r
            p = v * i

        elif "V" in values and "P" in values:
            v, p = values["V"], values["P"]
            i = p / v
            r = v / i

        elif "I" in values and "R" in values:
            i, r = values["I"], values["R"]
            v = i * r
            p = v * i

        elif "I" in values and "P" in values:
            i, p = values["I"], values["P"]
            v = p / i
            r = v / i

        elif "R" in values and "P" in values:
            r, p = values["R"], values["P"]
            i = math.sqrt(p / r)
            v = i * r

        if v <= 0 or i <= 0 or r <= 0 or p <= 0:
            print("Values must be positive")
            return

        print("\n--- RESULTS ---")
        print(f"Voltage    = {v:.4f} V")
        print(f"Current    = {i:.4f} A")
        print(f"Resistance = {r:.4f} Ohm")
        print(f"Power      = {p:.4f} W")

    except (ValueError, ZeroDivisionError):
        print("Invalid values")
        
def resistors():
    values = list(map(float, input("Enter resistors separated by space: ").split()))
    print("Series:", sum(values), "Ohm")
    print("Parallel:", 1 / sum(1 / x for x in values), "Ohm")


def capacitors():
    values = list(map(float, input("Enter capacitors in uF: ").split()))
    print("Series:", 1 / sum(1 / x for x in values), "uF")
    print("Parallel:", sum(values), "uF")


def impedance():
    r = float(input("Resistance: "))
    l = float(input("Inductance (mH): ")) / 1000
    c = float(input("Capacitance (uF): ")) / 1000000
    f = float(input("Frequency (Hz): "))

    xl = 2 * math.pi * f * l
    xc = 1 / (2 * math.pi * f * c)
    z = math.sqrt(r**2 + (xl - xc)**2)

    print("XL =", xl, "Ohm")
    print("XC =", xc, "Ohm")
    print("Total Impedance =", z, "Ohm")


def voltage_divider():
    vin = float(input("Vin: "))
    r1 = float(input("R1: "))
    r2 = input("R2 (Enter to find it): ")

    if r2:
        r2 = float(r2)
        print("Vout =", vin * r2 / (r1 + r2), "V")
    else:
        vout = float(input("Desired Vout: "))
        print("R2 =", vout * r1 / (vin - vout), "Ohm")


def current_divider():
    current = float(input("Total Current: "))
    r1 = float(input("R1: "))
    r2 = float(input("R2: "))

    print("I1 =", current * r2 / (r1 + r2), "A")
    print("I2 =", current * r1 / (r1 + r2), "A")


def led_resistor():
    supply = float(input("Supply Voltage: "))
    led = float(input("LED Voltage: "))
    current = float(input("LED Current (mA): ")) / 1000

    r = (supply - led) / current
    print("Required Resistance =", r, "Ohm")


def resistor_colors():
    colors = {
        "black": 0, "brown": 1, "red": 2, "orange": 3,
        "yellow": 4, "green": 5, "blue": 6,
        "violet": 7, "gray": 8, "white": 9
    }

    first = input("First color: ").lower()
    second = input("Second color: ").lower()
    third = input("Multiplier color: ").lower()

    try:
        value = (colors[first] * 10 + colors[second]) * 10**colors[third]
        print("Resistance =", value, "Ohm")
    except:
        print("Invalid colors")


def timer_555():
    r1 = float(input("R1 (Ohm): "))
    r2 = float(input("R2 (Ohm): "))
    c = float(input("Capacitor (uF): ")) / 1000000

    ton = 0.693 * (r1 + r2) * c
    toff = 0.693 * r2 * c
    frequency = 1 / (ton + toff)

    print("ON Time =", ton, "s")
    print("OFF Time =", toff, "s")
    print("Frequency =", frequency, "Hz")


while True:
    print("\n--- ELECTRONICS CALCULATOR ---")
    print("1. Ohm's Law")
    print("2. Resistors")
    print("3. Capacitors")
    print("4. Impedance")
    print("5. Voltage Divider")
    print("6. Current Divider")
    print("7. LED Resistor")
    print("8. Resistor Colors")
    print("9. 555 Timer")
    print("0. Exit")

    choice = input("Choose: ")

    if choice == "1":
        ohms_law()
    elif choice == "2":
        resistors()
    elif choice == "3":
        capacitors()
    elif choice == "4":
        impedance()
    elif choice == "5":
        voltage_divider()
    elif choice == "6":
        current_divider()
    elif choice == "7":
        led_resistor()
    elif choice == "8":
        resistor_colors()
    elif choice == "9":
        timer_555()
    elif choice == "0":
        break
    else:
        print("Invalid choice")