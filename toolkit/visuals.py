"""Programmatic schematics and waveforms drawn with Matplotlib."""

from __future__ import annotations

import math

import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle


matplotlib.rcParams["font.family"] = "DejaVu Sans"


DEFAULT_COLORS = {
    "bg": "#12151C",
    "panel": "#1C222D",
    "card": "#252E3B",
    "border": "#2A3342",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
    "accent": "#00C8A0",
    "blue": "#3B82F6",
    "red": "#F87171",
}


def _palette(palette):
    merged = dict(DEFAULT_COLORS)
    if palette:
        merged.update(palette)
    return merged


def _clean_axis(ax, palette):
    ax.set_facecolor(palette["panel"])
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_aspect("equal", adjustable="box")


def _wave_axis(ax, palette):
    ax.set_facecolor(palette["panel"])
    for spine in ax.spines.values():
        spine.set_color(palette["border"])
    ax.tick_params(colors=palette["muted"], labelsize=7)
    ax.grid(True, color=palette["border"], linewidth=0.6, alpha=0.75)
    ax.set_axisbelow(True)


def _value(values, key, default=None):
    if not values:
        return default
    value = values.get(key, default)
    return default if value is None else value


def _fmt(value, unit="", decimals=3):
    if value is None:
        return "—"
    if abs(value) >= 1e6 or (value != 0 and abs(value) < 1e-3):
        return f"{value:.{decimals}e} {unit}".strip()
    return f"{value:.{decimals}g} {unit}".strip()


def _text(ax, x, y, text, palette, size=9, color=None, weight="normal", ha="center", va="center"):
    ax.text(
        x,
        y,
        text,
        color=color or palette["text"],
        fontsize=size,
        fontweight=weight,
        ha=ha,
        va=va,
        family="DejaVu Sans",
    )


def _wire(ax, points, palette, color=None, width=1.8):
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    ax.plot(xs, ys, color=color or palette["accent"], linewidth=width, solid_capstyle="round")


def _node(ax, x, y, palette):
    ax.add_patch(Circle((x, y), 0.11, facecolor=palette["accent"], edgecolor=palette["panel"], linewidth=1))


def _resistor(ax, x, y, label, palette, vertical=True, width=1.9, height=0.9, value_text=""):
    if vertical:
        ax.add_patch(
            FancyBboxPatch(
                (x - width / 2, y - height / 2),
                width,
                height,
                boxstyle="round,pad=0.05,rounding_size=0.12",
                facecolor=palette["card"],
                edgecolor=palette["accent"],
                linewidth=1.5,
            )
        )
        _wire(ax, [(x, y - height / 2 - 0.45), (x, y - height / 2)], palette)
        _wire(ax, [(x, y + height / 2), (x, y + height / 2 + 0.45)], palette)
        _text(ax, x + 0.55, y + 0.08, label, palette, size=8.5, weight="bold", ha="left")
        if value_text:
            _text(ax, x + 0.55, y - 0.38, value_text, palette, size=7.5, color=palette["muted"], ha="left")
    else:
        ax.add_patch(
            FancyBboxPatch(
                (x - width / 2, y - height / 2),
                width,
                height,
                boxstyle="round,pad=0.05,rounding_size=0.12",
                facecolor=palette["card"],
                edgecolor=palette["accent"],
                linewidth=1.5,
            )
        )
        _wire(ax, [(x - width / 2 - 0.45, y), (x - width / 2, y)], palette)
        _wire(ax, [(x + width / 2, y), (x + width / 2 + 0.45, y)], palette)
        _text(ax, x, y + 0.5, label, palette, size=8.5, weight="bold")
        if value_text:
            _text(ax, x, y - 0.52, value_text, palette, size=7.5, color=palette["muted"])


def _battery(ax, x, y, palette):
    _wire(ax, [(x, y - 1.0), (x, y - 0.25)], palette)
    _wire(ax, [(x, y + 0.25), (x, y + 1.0)], palette)
    _wire(ax, [(x - 0.45, y - 0.25), (x + 0.45, y - 0.25)], palette, width=2.4)
    _wire(ax, [(x - 0.7, y + 0.25), (x + 0.7, y + 0.25)], palette, width=2.4)
    _text(ax, x - 0.85, y - 0.4, "−", palette, size=11, weight="bold")
    _text(ax, x - 0.85, y + 0.4, "+", palette, size=10, weight="bold")


def _ground(ax, x, y, palette):
    _wire(ax, [(x, y), (x, y - 0.35)], palette)
    _wire(ax, [(x - 0.42, y - 0.35), (x + 0.42, y - 0.35)], palette)
    _wire(ax, [(x - 0.28, y - 0.52), (x + 0.28, y - 0.52)], palette)
    _wire(ax, [(x - 0.14, y - 0.68), (x + 0.14, y - 0.68)], palette)


def _capacitor(ax, x, y, label, palette, value_text="", vertical=True):
    if vertical:
        _wire(ax, [(x, y + 0.9), (x, y + 0.22)], palette)
        _wire(ax, [(x, y - 0.22), (x, y - 0.9)], palette)
        _wire(ax, [(x - 0.55, y + 0.22), (x + 0.55, y + 0.22)], palette, width=2.4)
        _wire(ax, [(x - 0.55, y - 0.22), (x + 0.55, y - 0.22)], palette, width=2.4)
        _text(ax, x + 0.65, y + 0.1, label, palette, size=8.5, weight="bold", ha="left")
        if value_text:
            _text(ax, x + 0.65, y - 0.34, value_text, palette, size=7.5, color=palette["muted"], ha="left")
    else:
        _wire(ax, [(x - 0.9, y), (x - 0.22, y)], palette)
        _wire(ax, [(x + 0.22, y), (x + 0.9, y)], palette)
        _wire(ax, [(x - 0.22, y - 0.55), (x - 0.22, y + 0.55)], palette, width=2.4)
        _wire(ax, [(x + 0.22, y - 0.55), (x + 0.22, y + 0.55)], palette, width=2.4)
        _text(ax, x, y - 0.85, label, palette, size=8.5, weight="bold")


def draw_voltage_divider(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    vin = _value(values, "vin")
    r1 = _value(values, "r1")
    r2 = _value(values, "r2")
    vout = _value(values, "vout")

    _wire(ax, [(1.2, 2.2), (1.2, 8.0), (4.0, 8.0), (4.0, 7.0)], palette)
    _wire(ax, [(4.0, 5.7), (4.0, 4.5)], palette)
    _wire(ax, [(4.0, 3.3), (4.0, 2.2), (8.3, 2.2)], palette)
    _wire(ax, [(4.0, 5.1), (7.2, 5.1)], palette)
    _battery(ax, 1.2, 5.1, palette)
    _resistor(ax, 4.0, 6.35, "R1", palette, value_text=_fmt(r1, "Ω"))
    _resistor(ax, 4.0, 3.95, "R2", palette, value_text=_fmt(r2, "Ω"))
    _node(ax, 4.0, 5.1, palette)
    _ground(ax, 1.2, 2.2, palette)
    ax.annotate(
        "",
        xy=(7.2, 4.35),
        xytext=(7.2, 5.85),
        arrowprops=dict(arrowstyle="->", color=palette["accent"], linewidth=1.5),
    )
    _text(ax, 7.45, 5.1, "Vout", palette, size=9, weight="bold", ha="left")
    _text(ax, 7.45, 4.6, _fmt(vout, "V"), palette, size=9, color=palette["accent"], ha="left")
    _text(ax, 1.2, 8.35, f"Vin = {_fmt(vin, 'V')}", palette, size=9, weight="bold")
    _text(ax, 1.2, 1.6, "Reference node", palette, size=7.5, color=palette["muted"])
    _text(ax, 7.6, 8.45, "Unloaded divider", palette, size=8, color=palette["blue"], weight="bold")
    _text(ax, 7.6, 8.05, "Iload = 0 A", palette, size=7.5, color=palette["muted"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_resistor(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    colors = list(_value(values, "colors", []))
    band_count = _value(values, "band_count", len(colors) or 4)
    value_text = _value(values, "value_text", "")
    tolerance_text = _value(values, "tolerance_text", "")

    body = FancyBboxPatch(
        (2.1, 4.05),
        5.8,
        1.9,
        boxstyle="round,pad=0.08,rounding_size=0.35",
        facecolor="#D9C7A3" if palette["bg"] == DEFAULT_COLORS["bg"] else "#E9DCC3",
        edgecolor=palette["border"],
        linewidth=1.5,
    )
    ax.add_patch(body)
    _wire(ax, [(0.5, 5.0), (2.1, 5.0)], palette, width=2.0)
    _wire(ax, [(7.9, 5.0), (9.5, 5.0)], palette, width=2.0)
    positions = [2.75, 3.45, 4.15, 4.85, 5.55, 6.25]
    for index in range(min(6, max(3, band_count))):
        color = colors[index] if index < len(colors) else "#7C8798"
        ax.add_patch(
            Rectangle(
                (positions[index] - 0.13, 4.18),
                0.26,
                1.64,
                facecolor=color,
                edgecolor=palette["border"],
                linewidth=0.6,
            )
        )
        _text(ax, positions[index], 3.75, str(index + 1), palette, size=7, color=palette["muted"])
    _text(ax, 5.0, 7.3, value_text or "Choose band colors", palette, size=14, weight="bold")
    _text(ax, 5.0, 2.75, tolerance_text or "3 to 6 band code", palette, size=8, color=palette["muted"])
    _text(ax, 5.0, 2.15, "Band order: digit / digit / multiplier / tolerance / temperature", palette, size=7.5, color=palette["blue"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_pwm(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _wave_axis(ax, palette)

    period = _value(values, "period", 1e-3)
    high_time = _value(values, "high_time", period * 0.25)
    duty = _value(values, "duty", high_time / period * 100)
    average = _value(values, "average_voltage")
    cycles = 3
    x = np.linspace(0, cycles * period, 1200)
    phase = np.mod(x, period)
    y = np.where(phase < high_time, 1.0, 0.0)
    ax.plot(x * 1000, y, color=palette["accent"], linewidth=2.0)
    ax.fill_between(x * 1000, 0, y, color=palette["accent"], alpha=0.12)
    ax.set_xlim(0, cycles * period * 1000)
    ax.set_ylim(-0.3, 1.45)
    ax.set_xlabel("Time (ms)", color=palette["muted"], fontsize=8)
    ax.set_ylabel("Logic level", color=palette["muted"], fontsize=8)
    ax.axhline(1, color=palette["border"], linewidth=0.7, linestyle="--")
    if average is not None:
        ax.axhline(average, color=palette["blue"], linewidth=1.2, linestyle=":", label="Average voltage")
        ax.legend(loc="upper right", fontsize=7, facecolor=palette["panel"], edgecolor=palette["border"], labelcolor=palette["muted"])
    ax.set_title(f"PWM waveform  |  duty = {duty:.2f}%", color=palette["text"], fontsize=10, fontweight="bold", pad=8)
    figure.subplots_adjust(left=0.12, right=0.96, top=0.86, bottom=0.18)


def draw_rc_curve(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _wave_axis(ax, palette)

    tau = _value(values, "tau", 1e-3)
    r = _value(values, "r")
    c = _value(values, "c")
    t = np.linspace(0, 5 * tau, 400)
    y = 1 - np.exp(-t / tau)
    ax.plot(t / tau, y, color=palette["accent"], linewidth=2.0)
    ax.axhline(1, color=palette["border"], linewidth=0.7, linestyle="--")
    ax.axvline(1, color=palette["blue"], linewidth=1.0, linestyle=":")
    ax.plot([1], [1 - math.exp(-1)], "o", color=palette["blue"], markersize=5)
    ax.text(1.12, 0.66, "1 τ = 63.2%", color=palette["blue"], fontsize=8)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("Time (multiples of τ)", color=palette["muted"], fontsize=8)
    ax.set_ylabel("Normalized voltage / current", color=palette["muted"], fontsize=8)
    ax.set_title(f"Exponential response  |  τ = {_fmt(tau, 's')}", color=palette["text"], fontsize=10, fontweight="bold", pad=8)
    if r is not None and c is not None:
        ax.text(0.03, 0.08, f"R = {_fmt(r, 'Ω')}   C = {_fmt(c, 'F')}", transform=ax.transAxes, color=palette["muted"], fontsize=8)
    figure.subplots_adjust(left=0.12, right=0.96, top=0.86, bottom=0.18)


def draw_rl_curve(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _wave_axis(ax, palette)

    tau = _value(values, "tau", 1e-3)
    r = _value(values, "r")
    l = _value(values, "l")
    t = np.linspace(0, 5 * tau, 400)
    y = 1 - np.exp(-t / tau)
    ax.plot(t / tau, y, color=palette["blue"], linewidth=2.0)
    ax.axhline(1, color=palette["border"], linewidth=0.7, linestyle="--")
    ax.axvline(1, color=palette["accent"], linewidth=1.0, linestyle=":")
    ax.plot([1], [1 - math.exp(-1)], "o", color=palette["accent"], markersize=5)
    ax.text(1.12, 0.66, "1 τ = 63.2%", color=palette["accent"], fontsize=8)
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("Time (multiples of τ)", color=palette["muted"], fontsize=8)
    ax.set_ylabel("Normalized current", color=palette["muted"], fontsize=8)
    ax.set_title(f"RL current rise  |  τ = {_fmt(tau, 's')}", color=palette["text"], fontsize=10, fontweight="bold", pad=8)
    if r is not None and l is not None:
        ax.text(0.03, 0.08, f"R = {_fmt(r, 'Ω')}   L = {_fmt(l, 'H')}", transform=ax.transAxes, color=palette["muted"], fontsize=8)
    figure.subplots_adjust(left=0.12, right=0.96, top=0.86, bottom=0.18)


def draw_555(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])

    ax = figure.add_subplot(1, 2, 1)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    r1 = _value(values, "r1")
    r2 = _value(values, "r2")
    c = _value(values, "c")
    frequency = _value(values, "frequency")
    duty = _value(values, "duty")

    _wire(ax, [(1.0, 8.9), (7.0, 8.9), (7.0, 7.7)], palette)
    _wire(ax, [(1.0, 8.9), (1.0, 8.1)], palette)
    _text(ax, 1.0, 9.25, "VCC", palette, size=8.5, weight="bold")
    _wire(ax, [(7.0, 6.1), (7.0, 5.1)], palette)
    _wire(ax, [(7.0, 3.9), (7.0, 2.6)], palette)
    _wire(ax, [(7.0, 3.9), (8.0, 3.9), (8.0, 4.8)], palette)
    _wire(ax, [(8.0, 6.1), (8.0, 6.6)], palette)
    _resistor(ax, 7.0, 6.9, "R1", palette, width=1.55, height=0.75, value_text=_fmt(r1, "Ω"))
    _resistor(ax, 7.0, 4.5, "R2", palette, width=1.55, height=0.75, value_text=_fmt(r2, "Ω"))
    _capacitor(ax, 7.0, 3.25, "C", palette, value_text=_fmt(c, "F"))
    _ground(ax, 7.0, 2.6, palette)
    _text(ax, 8.25, 6.35, "DIS", palette, size=7, color=palette["muted"], ha="left")
    _text(ax, 8.25, 4.05, "THR", palette, size=7, color=palette["muted"], ha="left")

    ax.add_patch(
        FancyBboxPatch(
            (3.3, 3.4),
            2.9,
            4.7,
            boxstyle="round,pad=0.08,rounding_size=0.18",
            facecolor=palette["card"],
            edgecolor=palette["blue"],
            linewidth=1.6,
        )
    )
    _text(ax, 4.75, 6.55, "555", palette, size=16, weight="bold", color=palette["blue"])
    _text(ax, 4.75, 5.95, "TIMER", palette, size=7, color=palette["muted"])
    _wire(ax, [(3.3, 7.55), (2.0, 7.55)], palette)
    _wire(ax, [(3.3, 5.2), (2.0, 5.2)], palette)
    _wire(ax, [(3.3, 4.2), (2.0, 4.2)], palette)
    _wire(ax, [(6.2, 5.2), (8.6, 5.2)], palette)
    _text(ax, 1.6, 7.8, "TRIG", palette, size=7, color=palette["muted"], ha="left")
    _text(ax, 1.6, 5.45, "CTRL", palette, size=7, color=palette["muted"], ha="left")
    _text(ax, 1.6, 4.45, "GND", palette, size=7, color=palette["muted"], ha="left")
    _text(ax, 8.85, 5.5, "OUT", palette, size=8, color=palette["accent"], weight="bold", ha="left")
    _text(ax, 4.75, 2.9, "Astable configuration", palette, size=8, color=palette["muted"])

    wave = figure.add_subplot(1, 2, 2)
    _wave_axis(wave, palette)
    on_time = _value(values, "on_time", 0.693 * (1000 + 10000) * 10e-6)
    off_time = _value(values, "off_time", 0.693 * 10000 * 10e-6)
    period = on_time + off_time
    x = np.linspace(0, 3 * period, 1500)
    phase = np.mod(x, period)
    y = np.where(phase < on_time, 1.0, 0.0)
    wave.plot(x * 1000, y, color=palette["accent"], linewidth=2.0)
    wave.fill_between(x * 1000, 0, y, color=palette["accent"], alpha=0.12)
    wave.set_xlim(0, 3 * period * 1000)
    wave.set_ylim(-0.3, 1.4)
    wave.set_xlabel("Time (ms)", color=palette["muted"], fontsize=8)
    wave.set_ylabel("Output", color=palette["muted"], fontsize=8)
    title = f"Square wave  |  {_fmt(frequency, 'Hz')}"
    if duty is not None:
        title += f"  |  {duty:.2f}% duty"
    wave.set_title(title, color=palette["text"], fontsize=9.5, fontweight="bold", pad=8)
    figure.subplots_adjust(left=0.03, right=0.97, top=0.88, bottom=0.17, wspace=0.18)


def draw_opamp(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    config = _value(values, "config", "inverting")
    gain = _value(values, "gain")
    output = _value(values, "output")
    vin = _value(values, "vin")
    rin = _value(values, "rin")
    rf = _value(values, "rf")

    triangle = plt.Polygon([[3.3, 2.4], [3.3, 7.6], [7.4, 5.0]], closed=True,
                           facecolor=palette["card"], edgecolor=palette["blue"], linewidth=1.8)
    ax.add_patch(triangle)
    _text(ax, 4.35, 5.0, "−", palette, size=16, weight="bold")
    _text(ax, 4.35, 6.65, "+", palette, size=13, weight="bold")
    _text(ax, 5.35, 4.1, "OP-AMP", palette, size=8, color=palette["muted"])
    _wire(ax, [(3.3, 6.65), (1.2, 6.65)], palette)
    _wire(ax, [(3.3, 3.35), (1.2, 3.35)], palette)
    _node(ax, 3.3, 6.65, palette)
    _node(ax, 3.3, 3.35, palette)
    _wire(ax, [(7.4, 5.0), (9.0, 5.0)], palette)
    _text(ax, 9.15, 5.45, "Vout", palette, size=8, weight="bold", color=palette["accent"], ha="left")
    if output is not None:
        _text(ax, 9.15, 4.95, _fmt(output, "V"), palette, size=9, color=palette["accent"], ha="left")
    _text(ax, 1.1, 7.0, "V+", palette, size=7.5, color=palette["muted"], ha="left")
    _text(ax, 1.1, 3.0, "V−", palette, size=7.5, color=palette["muted"], ha="left")

    if config == "follower":
        _wire(ax, [(7.4, 5.0), (8.2, 5.0), (8.2, 7.9), (3.3, 7.9), (3.3, 6.65)], palette)
        _wire(ax, [(1.2, 6.65), (2.2, 6.65), (2.2, 7.9)], palette)
        _text(ax, 5.2, 8.2, "unity feedback", palette, size=7.5, color=palette["muted"])
    elif config == "non_inverting":
        _wire(ax, [(3.3, 6.65), (2.1, 6.65), (2.1, 8.2), (1.2, 8.2)], palette)
        _resistor(ax, 2.7, 3.35, "R1", palette, vertical=False, width=1.5, height=0.65, value_text=_fmt(rin, "Ω"))
        _wire(ax, [(2.1, 3.35), (1.2, 3.35)], palette)
        _ground(ax, 1.2, 3.35, palette)
        _resistor(ax, 5.3, 7.5, "Rf", palette, vertical=False, width=1.5, height=0.65, value_text=_fmt(rf, "Ω"))
        _wire(ax, [(3.3, 6.65), (3.3, 7.5), (4.55, 7.5)], palette)
        _wire(ax, [(6.05, 7.5), (8.2, 7.5), (8.2, 5.0), (7.4, 5.0)], palette)
        _node(ax, 3.3, 3.35, palette)
    elif config == "summing":
        _resistor(ax, 2.0, 8.0, "R1", palette, vertical=False, width=1.4, height=0.6)
        _resistor(ax, 2.0, 6.4, "R2", palette, vertical=False, width=1.4, height=0.6)
        _resistor(ax, 2.0, 4.8, "R3", palette, vertical=False, width=1.4, height=0.6)
        _wire(ax, [(2.7, 8.0), (3.3, 8.0), (3.3, 6.65)], palette)
        _wire(ax, [(2.7, 6.4), (3.3, 6.4)], palette)
        _wire(ax, [(2.7, 4.8), (3.3, 4.8), (3.3, 3.35)], palette)
        _resistor(ax, 5.3, 7.5, "Rf", palette, vertical=False, width=1.5, height=0.65, value_text=_fmt(rf, "Ω"))
        _wire(ax, [(3.3, 6.65), (3.3, 7.5), (4.55, 7.5)], palette)
        _wire(ax, [(6.05, 7.5), (8.2, 7.5), (8.2, 5.0), (7.4, 5.0)], palette)
    else:
        _resistor(ax, 2.0, 6.65, "Rin", palette, vertical=False, width=1.4, height=0.65, value_text=_fmt(rin, "Ω"))
        _wire(ax, [(1.2, 6.65), (1.3, 6.65)], palette)
        _wire(ax, [(2.7, 6.65), (3.3, 6.65)], palette)
        _resistor(ax, 5.3, 7.5, "Rf", palette, vertical=False, width=1.5, height=0.65, value_text=_fmt(rf, "Ω"))
        _wire(ax, [(3.3, 6.65), (3.3, 7.5), (4.55, 7.5)], palette)
        _wire(ax, [(6.05, 7.5), (8.2, 7.5), (8.2, 5.0), (7.4, 5.0)], palette)
        _node(ax, 3.3, 6.65, palette)
        _wire(ax, [(1.2, 3.35), (3.3, 3.35)], palette)
        _ground(ax, 1.2, 3.35, palette)

    label = config.replace("_", " ").title()
    _text(ax, 5.0, 1.35, label, palette, size=10, weight="bold", color=palette["blue"])
    text = f"Gain = {gain:.3f}" if gain is not None else "Gain = —"
    if vin is not None:
        text += f"   |   Vin = {_fmt(vin, 'V')}"
    _text(ax, 5.0, 0.75, text, palette, size=8, color=palette["muted"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_rlc_response(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _wave_axis(ax, palette)

    f0 = _value(values, "frequency", 1000.0)
    q = _value(values, "quality", 10.0)
    if f0 is None or f0 <= 0:
        f0 = 1000.0
    if q is None or q <= 0:
        q = 1.0
    ratio = np.logspace(-1.5, 1.5, 700)
    magnitude = 1 / np.sqrt(1 + (q ** 2) * (ratio - 1 / ratio) ** 2)
    ax.semilogx(ratio, magnitude, color=palette["accent"], linewidth=2.0)
    ax.axvline(1.0, color=palette["blue"], linewidth=1.0, linestyle=":")
    ax.axhline(1 / math.sqrt(2), color=palette["border"], linewidth=0.8, linestyle="--")
    ax.set_xlim(10 ** -1.5, 10 ** 1.5)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("Frequency / f₀", color=palette["muted"], fontsize=8)
    ax.set_ylabel("Normalized response", color=palette["muted"], fontsize=8)
    ax.set_title(f"Series RLC response  |  f₀ = {_fmt(f0, 'Hz')}  |  Q = {q:.3g}", color=palette["text"], fontsize=9.5, fontweight="bold", pad=8)
    ax.text(1.12, 0.08, "−3 dB", color=palette["muted"], fontsize=7, transform=ax.transData)
    figure.subplots_adjust(left=0.12, right=0.96, top=0.86, bottom=0.18)


def draw_led_circuit(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    supply = _value(values, "supply")
    vf = _value(values, "vf")
    current = _value(values, "current")
    resistance = _value(values, "resistance")

    _battery(ax, 1.1, 4.8, palette)
    _wire(ax, [(1.1, 5.8), (1.1, 8.2), (4.2, 8.2)], palette)
    _resistor(ax, 4.9, 8.2, "R", palette, vertical=False, width=1.5, height=0.75, value_text=_fmt(resistance, "Ω"))
    _wire(ax, [(5.65, 8.2), (7.1, 8.2), (7.1, 7.2)], palette)
    ax.add_patch(plt.Polygon([[6.6, 7.1], [7.6, 7.1], [7.1, 6.1]], closed=True, facecolor=palette["accent"], edgecolor=palette["accent"]))
    _wire(ax, [(6.6, 6.1), (7.6, 6.1)], palette, width=2.4)
    _wire(ax, [(7.1, 6.1), (7.1, 3.7), (1.1, 3.7)], palette)
    _ground(ax, 1.1, 3.7, palette)
    _text(ax, 1.1, 6.8, _fmt(supply, "V"), palette, size=8.5, weight="bold")
    _text(ax, 7.55, 6.55, "LED", palette, size=8.5, weight="bold", ha="left", color=palette["accent"])
    _text(ax, 7.55, 6.0, f"Vf = {_fmt(vf, 'V')}", palette, size=7.5, color=palette["muted"], ha="left")
    _text(ax, 7.55, 5.5, f"I = {_fmt(current, 'A')}", palette, size=7.5, color=palette["muted"], ha="left")
    _text(ax, 5.0, 1.5, "Series LED current limiter", palette, size=10, weight="bold", color=palette["blue"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_power_triangle(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    real = _value(values, "real", 100.0)
    reactive = _value(values, "reactive", 50.0)
    apparent = _value(values, "apparent", math.hypot(real, reactive))
    scale = 7.5 / max(apparent, 1e-12)
    x_end = 1.0 + real * scale
    y_end = 1.0 + reactive * scale
    _wire(ax, [(1.0, 1.0), (x_end, 1.0)], palette, color=palette["accent"], width=2.5)
    _wire(ax, [(x_end, 1.0), (x_end, y_end)], palette, color=palette["blue"], width=2.5)
    _wire(ax, [(1.0, 1.0), (x_end, y_end)], palette, color=palette["muted"], width=2.0)
    _text(ax, (1.0 + x_end) / 2, 1.35, f"P = {_fmt(real, 'W')}", palette, size=9, color=palette["accent"])
    _text(ax, x_end + 0.25, (1.0 + y_end) / 2, f"Q = {_fmt(reactive, 'var')}", palette, size=9, color=palette["blue"], ha="left")
    _text(ax, (1.0 + x_end) / 2 - 0.2, (1.0 + y_end) / 2 + 0.25, f"S = {_fmt(apparent, 'VA')}", palette, size=9, color=palette["text"])
    _text(ax, 5.0, 9.0, "Power triangle", palette, size=11, weight="bold", color=palette["blue"])
    _text(ax, 5.0, 8.4, "P = real power   Q = reactive power   S = apparent power", palette, size=7.5, color=palette["muted"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_logic(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    gate = _value(values, "gate", "AND")
    a = _value(values, "a", 0)
    b = _value(values, "b", 0)
    output = _value(values, "output", 0)
    rows = [(0, 0), (0, 1), (1, 0), (1, 1)]
    rows = [(x, y) for x, y in rows if not (gate == "NOT A" and x == 1)]
    _text(ax, 3.5, 9.2, f"{gate} truth table", palette, size=11, weight="bold", color=palette["blue"])
    headers = ["A", "B", "Y"] if gate != "NOT A" else ["A", "Y"]
    xs = [2.7, 4.0, 5.3] if gate != "NOT A" else [3.0, 4.7]
    for x, header in zip(xs, headers):
        _text(ax, x, 8.45, header, palette, size=9, weight="bold", color=palette["muted"])
    for index, (row_a, row_b) in enumerate(rows):
        y = 7.7 - index * 0.75
        result = _logic_result(gate, row_a, row_b)
        highlight = row_a == a and row_b == b
        color = palette["accent"] if highlight else palette["text"]
        _text(ax, xs[0], y, str(row_a), palette, size=9, color=color)
        if gate != "NOT A":
            _text(ax, xs[1], y, str(row_b), palette, size=9, color=color)
            _text(ax, xs[2], y, str(result), palette, size=9, color=color, weight="bold")
        else:
            _text(ax, xs[1], y, str(result), palette, size=9, color=color, weight="bold")

    ax.add_patch(
        FancyBboxPatch(
            (2.0, 1.2),
            5.9,
            1.4,
            boxstyle="round,pad=0.08,rounding_size=0.15",
            facecolor=palette["card"],
            edgecolor=palette["border"],
            linewidth=1.0,
        )
    )
    _text(ax, 3.1, 1.9, f"A={a}", palette, size=9, color=palette["text"])
    if gate != "NOT A":
        _text(ax, 5.0, 1.9, f"B={b}", palette, size=9, color=palette["text"])
    _text(ax, 6.7, 1.9, f"Y={output}", palette, size=10, weight="bold", color=palette["accent"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def _logic_result(gate, a, b):
    operations = {
        "AND": a & b,
        "OR": a | b,
        "NAND": 1 - (a & b),
        "NOR": 1 - (a | b),
        "XOR": a ^ b,
        "XNOR": 1 - (a ^ b),
        "NOT A": 1 - a,
    }
    return operations.get(gate, 0)


def draw_network(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    component_type = _value(values, "component_type", "Resistors")
    unit = {"Resistors": "Ω", "Inductors": "H", "Capacitors": "F"}.get(component_type, "")
    values_list = _value(values, "values", [])
    series = _value(values, "series")
    parallel = _value(values, "parallel")

    _text(ax, 5.0, 9.2, f"{component_type} network", palette, size=11, weight="bold", color=palette["blue"])
    _text(ax, 2.6, 8.2, "Series connection", palette, size=8, color=palette["muted"])
    _wire(ax, [(0.8, 6.9), (1.2, 6.9)], palette)
    for index in range(3):
        x = 1.9 + index * 1.7
        _resistor(ax, x, 6.9, f"{chr(82 + index)}", palette, vertical=False, width=1.0, height=0.55)
        if index < 2:
            _wire(ax, [(x + 0.95, 6.9), (x + 1.2, 6.9)], palette)
    _wire(ax, [(6.55, 6.9), (7.2, 6.9)], palette)
    _text(ax, 4.0, 5.55, f"Series = {_fmt(series, unit)}", palette, size=8.5, color=palette["accent"])

    _text(ax, 2.6, 4.5, "Parallel connection", palette, size=8, color=palette["muted"])
    _wire(ax, [(1.3, 3.8), (1.3, 2.0)], palette)
    _wire(ax, [(6.2, 3.8), (6.2, 2.0)], palette)
    for index in range(3):
        y = 3.45 - index * 0.55
        _wire(ax, [(1.3, y), (2.1, y)], palette)
        _resistor(ax, 3.0, y, f"{chr(82 + index)}", palette, vertical=False, width=1.2, height=0.4)
        _wire(ax, [(4.0, y), (6.2, y)], palette)
    _text(ax, 4.0, 1.35, f"Parallel = {_fmt(parallel, unit)}", palette, size=8.5, color=palette["blue"])
    if values_list:
        preview = ", ".join(_fmt(value, unit.replace("Ω", "")) for value in values_list[:4])
        _text(ax, 8.8, 1.0, f"Inputs: {preview}", palette, size=7, color=palette["muted"], ha="right")
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_capacitor_code(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    code = _value(values, "code", "104")
    value_text = _value(values, "value_text", "")
    tolerance = _value(values, "tolerance", "")
    _text(ax, 5.0, 8.8, "Capacitor code", palette, size=11, weight="bold", color=palette["blue"])
    _capacitor(ax, 5.0, 5.2, "C", palette, value_text=value_text)
    _text(ax, 5.0, 3.4, code, palette, size=20, weight="bold", color=palette["accent"])
    _text(ax, 5.0, 2.7, tolerance or "Tolerance not specified", palette, size=8, color=palette["muted"])
    _text(ax, 5.0, 1.8, "First two digits × 10^(third digit) pF", palette, size=7.5, color=palette["muted"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_current_divider(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    total = _value(values, "total")
    i1 = _value(values, "i1")
    i2 = _value(values, "i2")
    r1 = _value(values, "r1")
    r2 = _value(values, "r2")

    _wire(ax, [(2.0, 8.8), (8.0, 8.8), (8.0, 7.3)], palette)
    _wire(ax, [(2.0, 8.8), (2.0, 7.3)], palette)
    _wire(ax, [(2.0, 5.7), (2.0, 1.8), (8.0, 1.8), (8.0, 5.7)], palette)
    _resistor(ax, 2.0, 6.5, "R1", palette, value_text=_fmt(r1, "Ω"))
    _resistor(ax, 8.0, 6.5, "R2", palette, value_text=_fmt(r2, "Ω"))
    _wire(ax, [(3.5, 8.8), (3.5, 8.25)], palette)
    _text(ax, 3.5, 9.1, f"Itotal = {_fmt(total, 'A')}", palette, size=9, weight="bold", color=palette["accent"])
    _text(ax, 2.0, 9.4, f"I1 = {_fmt(i1, 'A')}", palette, size=8, color=palette["accent"])
    _text(ax, 8.0, 9.4, f"I2 = {_fmt(i2, 'A')}", palette, size=8, color=palette["blue"])
    _text(ax, 2.0, 1.05, "Parallel branches", palette, size=8, color=palette["muted"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


def draw_impedance(figure, palette, values=None):
    palette = _palette(palette)
    figure.clear()
    figure.set_facecolor(palette["bg"])
    ax = figure.add_subplot(111)
    _clean_axis(ax, palette)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    r = _value(values, "r")
    l = _value(values, "l")
    c = _value(values, "c")
    f = _value(values, "frequency")
    xl = _value(values, "xl")
    xc = _value(values, "xc")
    z = _value(values, "z")

    _wire(ax, [(0.8, 6.4), (1.5, 6.4)], palette)
    _resistor(ax, 2.4, 6.4, "R", palette, vertical=False, width=1.3, height=0.65, value_text=_fmt(r, "Ω"))
    _wire(ax, [(3.45, 6.4), (4.2, 6.4)], palette)
    _resistor(ax, 5.0, 6.4, "L", palette, vertical=False, width=1.3, height=0.65, value_text=_fmt(l, "H"))
    _wire(ax, [(6.05, 6.4), (6.8, 6.4)], palette)
    _capacitor(ax, 7.6, 6.4, "C", palette, value_text=_fmt(c, "F"), vertical=False)
    _wire(ax, [(8.5, 6.4), (9.2, 6.4)], palette)
    _wire(ax, [(9.2, 6.4), (9.2, 4.7), (0.8, 4.7), (0.8, 6.4)], palette)
    _text(ax, 9.3, 5.9, f"f = {_fmt(f, 'Hz')}", palette, size=8, color=palette["muted"], ha="left")
    _text(ax, 5.0, 8.8, "Series RLC impedance", palette, size=11, weight="bold", color=palette["blue"])
    _text(ax, 5.0, 3.9, f"XL = {_fmt(xl, 'Ω')}   XC = {_fmt(xc, 'Ω')}", palette, size=8.5, color=palette["muted"])
    _text(ax, 5.0, 3.0, f"Z = {_fmt(z, 'Ω')}", palette, size=14, weight="bold", color=palette["accent"])
    figure.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.04)


VISUAL_FUNCTIONS = {
    "voltage_divider": draw_voltage_divider,
    "resistor": draw_resistor,
    "timer555": draw_555,
    "pwm": draw_pwm,
    "rc_curve": draw_rc_curve,
    "rl_curve": draw_rl_curve,
    "opamp": draw_opamp,
    "rlc_response": draw_rlc_response,
    "led": draw_led_circuit,
    "power_triangle": draw_power_triangle,
    "logic": draw_logic,
    "network": draw_network,
    "capacitor": draw_capacitor_code,
    "current_divider": draw_current_divider,
    "impedance": draw_impedance,
}


def render_visual(figure, visual_key, palette, values=None):
    """Clear and redraw a figure for a visual key."""
    function = VISUAL_FUNCTIONS.get(visual_key)
    if function is None:
        figure.clear()
        figure.set_facecolor((palette or DEFAULT_COLORS)["bg"])
        ax = figure.add_subplot(111)
        _clean_axis(ax, _palette(palette))
        _text(ax, 5, 5, "No diagram is available for this tool.", _palette(palette), size=9, color=_palette(palette)["muted"])
        return
    function(figure, palette, values)


__all__ = ["VISUAL_FUNCTIONS", "render_visual", "DEFAULT_COLORS"]
