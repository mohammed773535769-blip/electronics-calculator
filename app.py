"""Modern CustomTkinter dashboard for the Electronics Calculator."""

import os
import tkinter as tk

import customtkinter as ctk

from calculators import (
    BAND_COLORS,
    MULTIPLIER_COLORS,
    UNIT_FACTORS,
    CalculatorError,
    combine_capacitors,
    combine_resistors,
    current_divider,
    format_engineering,
    impedance,
    led_resistor,
    ohms_law,
    parse_number,
    parse_number_list,
    resistor_color_code,
    timer_555,
    voltage_divider,
    voltage_divider_for_r2,
)


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


BG = "#12151C"
PANEL = "#1C222D"
PANEL_LIGHT = "#252E3B"
INPUT = "#111720"
SIDEBAR = "#0D1118"
BORDER = "#2A3342"
ACCENT = "#00C8A0"
ACCENT_HOVER = "#00A987"
ACCENT_DARK = "#1E5A4F"
BLUE = "#3B82F6"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
RED = "#F87171"
RED_BG = "#3A1D26"
RESULT_BG = "#14231F"
RESULT_ROW = "#1B2A26"
UNIT_BG = "#25303D"
FONT_FAMILY = "Segoe UI"


TOOLS = [
    {
        "key": "ohms",
        "title": "Ohm's Law",
        "icon": "Ω",
        "eyebrow": "Circuit fundamentals",
        "description": "Solve V, I, R and P from any two values.",
        "formula": "V = I × R   •   P = V × I   •   P = I² × R",
    },
    {
        "key": "resistors",
        "title": "Resistor Calculator",
        "icon": "R",
        "eyebrow": "Passive components",
        "description": "Combine resistors in series or parallel.",
        "formula": "Series: R₁ + R₂ + ...   •   Parallel: 1 / (1/R₁ + 1/R₂ + ...)",
    },
    {
        "key": "capacitors",
        "title": "Capacitor Calculator",
        "icon": "C",
        "eyebrow": "Passive components",
        "description": "Compare series and parallel capacitance.",
        "formula": "Parallel: C₁ + C₂ + ...   •   Series: 1 / (1/C₁ + 1/C₂ + ...)",
    },
    {
        "key": "impedance",
        "title": "Impedance Calculator",
        "icon": "Z",
        "eyebrow": "AC analysis",
        "description": "Reactance and total impedance at a frequency.",
        "formula": "X_L = 2πfL   •   X_C = 1/(2πfC)\nZ = √(R² + (X_L − X_C)²)",
    },
    {
        "key": "voltage_divider",
        "title": "Voltage Divider",
        "icon": "V",
        "eyebrow": "Circuit design",
        "description": "Find Vout or the resistor for a target.",
        "formula": "Vout = Vin × R2 / (R1 + R2)",
    },
    {
        "key": "current_divider",
        "title": "Current Divider",
        "icon": "I",
        "eyebrow": "Circuit design",
        "description": "Split current across two parallel resistors.",
        "formula": "I1 = Itotal × R2 / (R1 + R2)   •   I2 = Itotal × R1 / (R1 + R2)",
    },
    {
        "key": "led",
        "title": "LED Resistor",
        "icon": "L",
        "eyebrow": "Component safety",
        "description": "Find a safe series resistor and power rating.",
        "formula": "R = (Vsupply − Vforward) / I   •   P = I²R",
    },
    {
        "key": "color_code",
        "title": "Resistor Color Code",
        "icon": "CC",
        "eyebrow": "Reference tool",
        "description": "Decode a 3-band resistor with live colour.",
        "formula": "R = (band 1 × 10 + band 2) × multiplier",
    },
    {
        "key": "timer",
        "title": "555 Timer",
        "icon": "555",
        "eyebrow": "Timing and pulse",
        "description": "Timing, frequency and duty cycle for astable mode.",
        "formula": "Ton = 0.693(R1 + R2)C   •   Toff = 0.693R2C",
    },
]

TOOL_LOOKUP = {tool["key"]: tool for tool in TOOLS}

RESISTANCE_UNITS = ["Ω", "kΩ", "MΩ"]
CAPACITANCE_UNITS = ["nF", "µF", "mF"]
INDUCTANCE_UNITS = ["mH", "H"]
FREQUENCY_UNITS = ["Hz", "kHz"]

COLOR_HEX = {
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


def app_font(size, weight="normal"):
    """Return a consistent Windows-friendly app font."""
    return (FONT_FAMILY, size, weight)


class InputField:
    """A labelled entry with an optional engineering-unit selector."""

    def __init__(self, parent, label, placeholder="", unit=None, units=None, default_unit=None):
        self.label = label
        self.units = units
        self.default_unit = default_unit or (units[0] if units else None)
        self.unit_menu = None

        self.frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.frame.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(self.frame, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ctk.CTkLabel(
            top,
            text=label,
            font=app_font(12, "bold"),
            text_color=TEXT,
            anchor="w",
        ).pack(side="left")

        if unit and not units:
            ctk.CTkLabel(
                top,
                text=unit,
                width=30,
                height=20,
                corner_radius=6,
                fg_color=UNIT_BG,
                text_color=ACCENT,
                font=app_font(10, "bold"),
            ).pack(side="right")

        self.entry = ctk.CTkEntry(
            self.frame,
            height=40,
            corner_radius=9,
            fg_color=INPUT,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT,
            placeholder_text=placeholder,
            placeholder_text_color=MUTED,
            font=app_font(13),
        )

        if units:
            self.entry.grid(row=1, column=0, sticky="ew", padx=(0, 8))
            self.unit_menu = ctk.CTkOptionMenu(
                self.frame,
                values=units,
                width=74,
                height=40,
                corner_radius=9,
                fg_color=INPUT,
                button_color=INPUT,
                button_hover_color=PANEL_LIGHT,
                dropdown_fg_color=PANEL,
                dropdown_hover_color=UNIT_BG,
                dropdown_text_color=TEXT,
                text_color=TEXT,
                font=app_font(11, "bold"),
                dropdown_font=app_font(11),
                anchor="center",
                dynamic_resizing=False,
            )
            self.unit_menu.grid(row=1, column=1, sticky="e")
            self.unit_menu.set(self.default_unit)
        else:
            self.entry.grid(row=1, column=0, sticky="ew")

        self.entry.bind("<FocusIn>", lambda _event: self.entry.configure(border_color=ACCENT))
        self.entry.bind("<FocusOut>", lambda _event: self.entry.configure(border_color=BORDER))

    def _factor(self):
        if self.unit_menu is None:
            return 1.0
        return UNIT_FACTORS[self.unit_menu.get()]

    def value(self):
        return parse_number(self.entry.get(), self.label) * self._factor()

    def optional_value(self):
        if not self.entry.get().strip():
            return None
        return self.value()

    def values(self):
        values = parse_number_list(self.entry.get(), self.label)
        factor = self._factor()
        return [value * factor for value in values]

    def clear(self):
        self.entry.delete(0, "end")
        if self.unit_menu is not None:
            self.unit_menu.set(self.default_unit)

    def set_enter(self, command):
        self.entry.bind("<Return>", lambda _event: command())



class ElectronicsCalculatorApp(ctk.CTk):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.title("Electronics Calculator")
        self.configure(fg_color=BG)
        self.geometry("1100x700")
        self.minsize(1000, 640)

        self.pages = {}
        self.nav_buttons = {}
        self.form_fields = {}
        self.result_bodies = {}
        self.calculate_actions = {}
        self.reset_actions = {}
        self.active_page = "dashboard"
        self.color_menus = []
        self.color_swatches = []
        self.color_readout = None
        self.voltage_mode = None
        self.voltage_r2_field = None
        self.voltage_vout_field = None

        self._build_shell()
        self._build_dashboard()
        self._build_ohms_page()
        self._build_resistors_page()
        self._build_capacitors_page()
        self._build_impedance_page()
        self._build_voltage_divider_page()
        self._build_current_divider_page()
        self._build_led_page()
        self._build_color_code_page()
        self._build_timer_page()
        self.show_page("dashboard")
        self.after(20, self._center_window)

    def _center_window(self):
        self.update_idletasks()
        width = max(1000, min(1200, self.winfo_screenwidth() - 80))
        height = max(640, min(760, self.winfo_screenheight() - 120))
        x = max(0, (self.winfo_screenwidth() - width) // 2)
        y = max(0, (self.winfo_screenheight() - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_shell(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        self.grid_columnconfigure(0, weight=1)

        main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        main.grid(row=0, column=0, sticky="nsew")
        main.grid_rowconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)

        sidebar = ctk.CTkFrame(main, width=252, fg_color=SIDEBAR, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(18, 14))

        badge = ctk.CTkFrame(brand, width=44, height=44, corner_radius=12, fg_color=ACCENT)
        badge.pack(side="left")
        badge.pack_propagate(False)
        ctk.CTkLabel(
            badge,
            text="EC",
            font=app_font(13, "bold"),
            text_color="#071B17",
        ).pack(expand=True)

        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(
            brand_text,
            text="Electronics Calculator",
            font=app_font(14, "bold"),
            text_color=TEXT,
            justify="left",
            wraplength=150,
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            brand_text,
            text="ENGINEERING TOOLKIT",
            font=app_font(8, "bold"),
            text_color=MUTED,
            anchor="w",
        ).pack(anchor="w", pady=(3, 0))

        ctk.CTkFrame(sidebar, height=1, fg_color=BORDER).pack(fill="x", padx=18)
        ctk.CTkLabel(
            sidebar,
            text="WORKSPACE",
            font=app_font(9, "bold"),
            text_color=MUTED,
            anchor="w",
        ).pack(fill="x", padx=22, pady=(16, 6))
        self._create_nav_button(sidebar, "dashboard", "⌂", "Dashboard")

        ctk.CTkLabel(
            sidebar,
            text="CALCULATORS",
            font=app_font(9, "bold"),
            text_color=MUTED,
            anchor="w",
        ).pack(fill="x", padx=22, pady=(15, 6))
        for tool in TOOLS:
            self._create_nav_button(sidebar, tool["key"], tool["icon"], tool["title"])

        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=18, pady=(6, 14))
        ctk.CTkFrame(footer, height=1, fg_color=BORDER).pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(
            footer,
            text="v2.0  •  SI READY",
            font=app_font(9, "bold"),
            text_color=MUTED,
            anchor="w",
        ).pack(anchor="w")
        self.content = ctk.CTkFrame(main, fg_color=BG, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)
        self._build_status_bar()

    def _create_nav_button(self, parent, key, icon, label):
        button = ctk.CTkButton(
            parent,
            text=f"{icon}    {label}",
            height=34,
            corner_radius=9,
            fg_color="transparent",
            hover_color="#171E28",
            border_width=1,
            border_color=SIDEBAR,
            text_color=MUTED,
            font=app_font(12, "bold"),
            anchor="w",
            border_spacing=8,
            cursor="hand2",
            command=lambda page_key=key: self.show_page(page_key),
        )
        button.pack(fill="x", padx=14, pady=1)
        self.nav_buttons[key] = button

    def _build_status_bar(self):
        bar = ctk.CTkFrame(self, height=34, fg_color=SIDEBAR, corner_radius=0)
        bar.grid(row=1, column=0, sticky="ew")
        bar.grid_propagate(False)

        left = ctk.CTkFrame(bar, fg_color="transparent")
        left.pack(side="left", fill="y", padx=22)
        self.status_dot = ctk.CTkLabel(
            left,
            text="●",
            font=app_font(9),
            text_color=BLUE,
        )
        self.status_dot.pack(side="left", pady=8)
        self.status_label = ctk.CTkLabel(
            left,
            text="Ready",
            font=app_font(10),
            text_color=MUTED,
        )
        self.status_label.pack(side="left", padx=(7, 0), pady=8)
        ctk.CTkLabel(
            bar,
            text="ENGINEERING MODE   •   ALL CALCULATIONS IN SI UNITS",
            font=app_font(9, "bold"),
            text_color="#64748B",
        ).pack(side="right", padx=22, pady=8)

    def _set_status(self, text, kind="ready"):
        colors = {
            "ready": BLUE,
            "success": ACCENT,
            "error": RED,
            "idle": MUTED,
        }
        self.status_label.configure(text=text)
        self.status_dot.configure(text_color=colors.get(kind, BLUE))

    def show_page(self, key):
        if key not in self.pages:
            return
        for page in self.pages.values():
            page.grid_remove()
        self.pages[key].grid(row=0, column=0, sticky="nsew")
        self.active_page = key

        for button_key, button in self.nav_buttons.items():
            selected = button_key == key
            button.configure(
                fg_color=PANEL if selected else "transparent",
                hover_color="#202834" if selected else "#171E28",
                text_color=TEXT if selected else MUTED,
                border_color=ACCENT_DARK if selected else SIDEBAR,
            )

        if key == "dashboard":
            self._set_status("Dashboard  •  choose a calculator", "ready")
        else:
            self._set_status(f"{TOOL_LOOKUP[key]['title']}  •  ready for input", "ready")

    def _build_dashboard(self):
        page = ctk.CTkFrame(self.content, fg_color=BG, corner_radius=0)
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(2, weight=1)
        self.pages["dashboard"] = page

        hero = ctk.CTkFrame(
            page,
            fg_color=PANEL,
            corner_radius=18,
            border_width=1,
            border_color=BORDER,
        )
        hero.grid(row=0, column=0, sticky="ew")
        hero.grid_columnconfigure(0, weight=1)

        hero_text = ctk.CTkFrame(hero, fg_color="transparent")
        hero_text.grid(row=0, column=0, sticky="w", padx=26, pady=22)
        ctk.CTkLabel(
            hero_text,
            text="ELECTRONICS CALCULATOR",
            font=app_font(9, "bold"),
            text_color=ACCENT,
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            hero_text,
            text="Circuit design, made clear.",
            font=app_font(27, "bold"),
            text_color=TEXT,
            anchor="w",
        ).pack(anchor="w", pady=(3, 3))
        ctk.CTkLabel(
            hero_text,
            text="A focused toolkit for component, circuit, and timing calculations.",
            font=app_font(11),
            text_color=MUTED,
            anchor="w",
        ).pack(anchor="w")

        stat = ctk.CTkFrame(
            hero,
            width=152,
            height=78,
            fg_color="#15201D",
            corner_radius=12,
            border_width=1,
            border_color=ACCENT_DARK,
        )
        stat.grid(row=0, column=1, padx=24, pady=20, sticky="e")
        stat.grid_propagate(False)
        ctk.CTkLabel(
            stat,
            text=f"{len(TOOLS):02d}",
            font=app_font(26, "bold"),
            text_color=ACCENT,
        ).pack(pady=(10, 0))
        ctk.CTkLabel(
            stat,
            text="CALCULATORS",
            font=app_font(8, "bold"),
            text_color=MUTED,
        ).pack()

        heading = ctk.CTkFrame(page, fg_color="transparent")
        heading.grid(row=1, column=0, sticky="ew", pady=(18, 10))
        ctk.CTkLabel(
            heading,
            text="QUICK ACCESS",
            font=app_font(10, "bold"),
            text_color=BLUE,
        ).pack(side="left")
        ctk.CTkLabel(
            heading,
            text="Choose a calculator to begin",
            font=app_font(10),
            text_color=MUTED,
        ).pack(side="right")

        tool_grid = ctk.CTkFrame(page, fg_color="transparent")
        tool_grid.grid(row=2, column=0, sticky="nsew")
        for column in range(3):
            tool_grid.grid_columnconfigure(column, weight=1, uniform="tool-columns")
        for row in range(3):
            tool_grid.grid_rowconfigure(row, weight=1, uniform="tool-rows")
        for index, tool in enumerate(TOOLS):
            self._make_tool_card(tool_grid, tool, index // 3, index % 3)

    def _make_tool_card(self, parent, tool, row, column):
        card = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
        )
        card.grid(row=row, column=column, sticky="nsew", padx=5, pady=4)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=14, pady=9)

        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.pack(fill="x")
        badge = ctk.CTkFrame(top, width=30, height=30, corner_radius=9, fg_color="#162B28")
        badge.pack(side="left")
        badge.pack_propagate(False)
        ctk.CTkLabel(
            badge,
            text=tool["icon"],
            font=app_font(11, "bold"),
            text_color=ACCENT,
        ).pack(expand=True)
        ctk.CTkLabel(
            top,
            text=tool["title"],
            font=app_font(12, "bold"),
            text_color=TEXT,
            anchor="w",
        ).pack(side="left", padx=(10, 0))

        ctk.CTkLabel(
            inner,
            text=tool["description"],
            font=app_font(10),
            text_color=MUTED,
            anchor="w",
            justify="left",
            wraplength=185,
        ).pack(fill="x", pady=(6, 2))

        ctk.CTkButton(
            inner,
            text="Open  →",
            width=84,
            height=24,
            corner_radius=7,
            fg_color="transparent",
            hover_color="#24303E",
            text_color=ACCENT,
            font=app_font(10, "bold"),
            anchor="w",
            cursor="hand2",
            command=lambda key=tool["key"]: self.show_page(key),
        ).pack(side="bottom", anchor="w")

    def _calculator_shell(self, key):
        meta = TOOL_LOOKUP[key]
        index = [tool["key"] for tool in TOOLS].index(key) + 1

        page = ctk.CTkFrame(self.content, fg_color=BG, corner_radius=0)
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        self.pages[key] = page

        header = ctk.CTkFrame(page, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(2, weight=1)
        badge = ctk.CTkFrame(
            header,
            width=48,
            height=48,
            fg_color="#142B26",
            corner_radius=13,
            border_width=1,
            border_color=ACCENT_DARK,
        )
        badge.grid(row=0, column=0, rowspan=2, sticky="w")
        badge.grid_propagate(False)
        ctk.CTkLabel(
            badge,
            text=meta["icon"],
            font=app_font(16, "bold"),
            text_color=ACCENT,
        ).pack(expand=True)

        ctk.CTkLabel(
            header,
            text=f"{index:02d}  /  {meta['eyebrow'].upper()}",
            font=app_font(9, "bold"),
            text_color=BLUE,
            anchor="w",
        ).grid(row=0, column=1, columnspan=2, sticky="w", padx=(14, 0))
        ctk.CTkLabel(
            header,
            text=meta["title"],
            font=app_font(24, "bold"),
            text_color=TEXT,
            anchor="w",
        ).grid(row=1, column=1, columnspan=2, sticky="w", padx=(14, 0), pady=(2, 0))
        ctk.CTkLabel(
            header,
            text=meta["description"],
            font=app_font(10),
            text_color=MUTED,
            justify="left",
            anchor="w",
            wraplength=720,
        ).grid(row=2, column=1, columnspan=2, sticky="w", padx=(14, 0), pady=(4, 0))

        body = ctk.CTkFrame(page, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)

        form_card = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=16,
            border_width=1,
            border_color=BORDER,
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        form_inner = ctk.CTkFrame(form_card, fg_color="transparent")
        form_inner.pack(fill="both", expand=True, padx=24, pady=20)

        form_header = ctk.CTkFrame(form_inner, fg_color="transparent")
        form_header.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(
            form_header,
            text="INPUT PARAMETERS",
            font=app_font(9, "bold"),
            text_color=ACCENT,
        ).pack(side="left")
        ctk.CTkLabel(
            form_header,
            text="Fill the required values below",
            font=app_font(9),
            text_color=MUTED,
        ).pack(side="right")

        result_card = ctk.CTkFrame(
            body,
            fg_color=RESULT_BG,
            corner_radius=16,
            border_width=1,
            border_color=ACCENT_DARK,
        )
        result_card.grid(row=0, column=1, sticky="nsew")
        result_inner = ctk.CTkFrame(result_card, fg_color="transparent")
        result_inner.pack(fill="both", expand=True, padx=22, pady=20)

        result_header = ctk.CTkFrame(result_inner, fg_color="transparent")
        result_header.pack(fill="x")
        ctk.CTkLabel(
            result_header,
            text="●",
            font=app_font(8),
            text_color=ACCENT,
        ).pack(side="left")
        ctk.CTkLabel(
            result_header,
            text="CALCULATED RESULT",
            font=app_font(9, "bold"),
            text_color=ACCENT,
        ).pack(side="left", padx=(6, 0))

        formula = ctk.CTkLabel(
            result_inner,
            text=meta["formula"],
            font=app_font(9),
            text_color="#7D9A93",
            justify="left",
            anchor="w",
            wraplength=220,
        )
        formula.pack(side="bottom", fill="x", pady=(12, 0))
        ctk.CTkFrame(result_inner, height=1, fg_color="#25443D").pack(
            side="bottom", fill="x", pady=(0, 10)
        )

        result_body = ctk.CTkFrame(result_inner, fg_color="transparent")
        result_body.pack(fill="both", expand=True, pady=(12, 0))
        self.result_bodies[key] = result_body
        self._show_placeholder(key, "Enter values and press Calculate.")
        return page, form_inner

    def _form_intro(self, parent, title, description):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=(8, 14))
        ctk.CTkLabel(
            frame,
            text=title,
            font=app_font(16, "bold"),
            text_color=TEXT,
            anchor="w",
        ).pack(anchor="w")
        ctk.CTkLabel(
            frame,
            text=description,
            font=app_font(10),
            text_color=MUTED,
            justify="left",
            anchor="w",
            wraplength=340,
        ).pack(anchor="w", pady=(3, 0))
        return frame

    def _add_field(self, key, parent, label, row, column, placeholder="", unit=None, units=None, columnspan=1):
        field = InputField(parent, label, placeholder, unit=unit, units=units)
        if columnspan == 1 and column == 0:
            padx = (0, 7)
        elif columnspan == 1 and column == 1:
            padx = (7, 0)
        else:
            padx = 0
        field.frame.grid(
            row=row,
            column=column,
            columnspan=columnspan,
            sticky="ew",
            padx=padx,
            pady=(0, 14),
        )
        self.form_fields.setdefault(key, []).append(field)
        return field

    def _add_actions(self, key, parent, calculate, reset=None):
        ctk.CTkFrame(parent, height=1, fg_color=BORDER).pack(fill="x", pady=(2, 14))
        actions = ctk.CTkFrame(parent, fg_color="transparent")
        actions.pack(fill="x", side="bottom")

        reset_action = reset or (lambda: self._reset_page(key))
        reset_button = ctk.CTkButton(
            actions,
            text="Reset",
            width=92,
            height=42,
            corner_radius=9,
            fg_color="transparent",
            hover_color=UNIT_BG,
            border_width=1,
            border_color=BORDER,
            text_color=MUTED,
            font=app_font(11, "bold"),
            command=reset_action,
            cursor="hand2",
        )
        reset_button.pack(side="right", padx=(0, 10))

        calculate_button = ctk.CTkButton(
            actions,
            text="Calculate",
            height=42,
            corner_radius=9,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#071B17",
            font=app_font(12, "bold"),
            command=calculate,
            cursor="hand2",
        )
        calculate_button.pack(side="right", fill="x", expand=True)

        for field in self.form_fields.get(key, []):
            field.set_enter(calculate)
        self.calculate_actions[key] = calculate
        self.reset_actions[key] = reset_action

    def _clear_fields(self, key):
        for field in self.form_fields.get(key, []):
            field.clear()

    def _reset_page(self, key):
        self._clear_fields(key)
        self._show_placeholder(key, "Enter values and press Calculate.")
        self._set_status(f"{TOOL_LOOKUP[key]['title']}  •  inputs cleared", "idle")

    def _show_placeholder(self, key, message):
        body = self.result_bodies[key]
        for child in body.winfo_children():
            child.destroy()

        box = ctk.CTkFrame(body, fg_color="transparent")
        box.pack(expand=True, pady=24)
        badge = ctk.CTkFrame(box, width=44, height=44, corner_radius=12, fg_color="#21352F")
        badge.pack()
        badge.pack_propagate(False)
        ctk.CTkLabel(
            badge,
            text="=",
            font=app_font(20, "bold"),
            text_color=ACCENT,
        ).pack(expand=True)
        ctk.CTkLabel(
            box,
            text="Ready for input",
            font=app_font(14, "bold"),
            text_color=TEXT,
        ).pack(pady=(10, 2))
        ctk.CTkLabel(
            box,
            text=message,
            font=app_font(9),
            text_color=MUTED,
            justify="center",
            wraplength=210,
        ).pack()

    def _show_result(self, key, rows, note=None):
        body = self.result_bodies[key]
        for child in body.winfo_children():
            child.destroy()

        ctk.CTkLabel(
            body,
            text="CALCULATION COMPLETE",
            font=app_font(8, "bold"),
            text_color=ACCENT,
            anchor="w",
        ).pack(fill="x", pady=(0, 8))

        for label, value in rows:
            row = ctk.CTkFrame(body, fg_color=RESULT_ROW, corner_radius=8)
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(
                row,
                text=label,
                font=app_font(9),
                text_color=MUTED,
                anchor="w",
            ).pack(side="left", padx=11, pady=9)
            ctk.CTkLabel(
                row,
                text=value,
                font=app_font(11, "bold"),
                text_color=TEXT,
                anchor="e",
                justify="right",
                wraplength=170,
            ).pack(side="right", padx=11, pady=9)

        if note:
            ctk.CTkLabel(
                body,
                text=note,
                font=app_font(8),
                text_color=MUTED,
                justify="left",
                anchor="w",
                wraplength=260,
            ).pack(fill="x", pady=(10, 0))
        self._set_status(f"{TOOL_LOOKUP[key]['title']}  •  result ready", "success")

    def _show_error(self, key, message):
        body = self.result_bodies[key]
        for child in body.winfo_children():
            child.destroy()

        card = ctk.CTkFrame(
            body,
            fg_color=RED_BG,
            corner_radius=10,
            border_width=1,
            border_color="#6B2B38",
        )
        card.pack(fill="x", pady=(4, 0))
        ctk.CTkLabel(
            card,
            text="CHECK YOUR INPUTS",
            font=app_font(9, "bold"),
            text_color=RED,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(12, 4))
        ctk.CTkLabel(
            card,
            text=message,
            font=app_font(10),
            text_color=TEXT,
            justify="left",
            anchor="w",
            wraplength=205,
        ).pack(fill="x", padx=14, pady=(0, 12))
        self._set_status(f"{TOOL_LOOKUP[key]['title']}  •  input error", "error")

    def _build_ohms_page(self):
        key = "ohms"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Solve from any two values",
            "Enter exactly two known values. The remaining voltage, current, resistance and power values are calculated.",
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1, uniform="ohms-fields")
        fields.grid_columnconfigure(1, weight=1, uniform="ohms-fields")

        voltage = self._add_field(key, fields, "Voltage", 0, 0, "e.g. 12", unit="V")
        current = self._add_field(key, fields, "Current", 0, 1, "e.g. 0.5", unit="A")
        resistance = self._add_field(key, fields, "Resistance", 1, 0, "e.g. 24", unit="Ω")
        power = self._add_field(key, fields, "Power", 1, 1, "e.g. 6", unit="W")

        def calculate():
            try:
                result = ohms_law(
                    voltage.optional_value(),
                    current.optional_value(),
                    resistance.optional_value(),
                    power.optional_value(),
                )
                rows = [
                    ("Voltage", format_engineering(result["voltage"], "V")),
                    ("Current", format_engineering(result["current"], "A")),
                    ("Resistance", format_engineering(result["resistance"], "Ω")),
                    ("Power", format_engineering(result["power"], "W")),
                ]
                self._show_result(key, rows, "Exactly two values must be supplied.")
            except CalculatorError as error:
                self._show_error(key, str(error))

        self._add_actions(key, form, calculate)

    def _build_resistors_page(self):
        key = "resistors"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Combine resistor values",
            "Separate values with commas or spaces. All values use the selected unit.",
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1)
        resistance_values = self._add_field(
            key,
            fields,
            "Resistance values",
            0,
            0,
            "100, 220, 330",
            units=RESISTANCE_UNITS,
            columnspan=2,
        )

        def calculate():
            try:
                values = resistance_values.values()
                result = combine_resistors(values)
                rows = [
                    ("Series equivalent", format_engineering(result["series"], "Ω")),
                    ("Parallel equivalent", format_engineering(result["parallel"], "Ω")),
                ]
                self._show_result(key, rows, f"{len(values)} resistors were combined.")
            except CalculatorError as error:
                self._show_error(key, str(error))

        self._add_actions(key, form, calculate)

    def _build_capacitors_page(self):
        key = "capacitors"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Combine capacitor values",
            "Separate values with commas or spaces. Series and parallel formulas are shown in the result card.",
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1)
        capacitance_values = self._add_field(
            key,
            fields,
            "Capacitance values",
            0,
            0,
            "10, 22, 47",
            units=CAPACITANCE_UNITS,
            columnspan=2,
        )

        def calculate():
            try:
                values = capacitance_values.values()
                result = combine_capacitors(values)
                rows = [
                    ("Series equivalent", format_engineering(result["series"], "F")),
                    ("Parallel equivalent", format_engineering(result["parallel"], "F")),
                ]
                self._show_result(key, rows, f"{len(values)} capacitors were combined.")
            except CalculatorError as error:
                self._show_error(key, str(error))

        self._add_actions(key, form, calculate)

    def _build_impedance_page(self):
        key = "impedance"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Analyse an RLC circuit",
            "Enter the resistance, inductance, capacitance and operating frequency. Reactance values are calculated in ohms.",
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1, uniform="impedance-fields")
        fields.grid_columnconfigure(1, weight=1, uniform="impedance-fields")

        resistance = self._add_field(
            key, fields, "Resistance", 0, 0, "e.g. 100", units=RESISTANCE_UNITS
        )
        inductance = self._add_field(
            key, fields, "Inductance", 0, 1, "e.g. 10", units=INDUCTANCE_UNITS
        )
        capacitance = self._add_field(
            key, fields, "Capacitance", 1, 0, "e.g. 10", units=CAPACITANCE_UNITS
        )
        frequency = self._add_field(
            key, fields, "Frequency", 1, 1, "e.g. 60", units=FREQUENCY_UNITS
        )

        def calculate():
            try:
                result = impedance(
                    resistance.value(),
                    inductance.value(),
                    capacitance.value(),
                    frequency.value(),
                )
                rows = [
                    ("Inductive reactance", format_engineering(result["xl"], "Ω")),
                    ("Capacitive reactance", format_engineering(result["xc"], "Ω")),
                    ("Total impedance", format_engineering(result["z"], "Ω")),
                ]
                self._show_result(key, rows)
            except CalculatorError as error:
                self._show_error(key, str(error))

        self._add_actions(key, form, calculate)

    def _build_voltage_divider_page(self):
        key = "voltage_divider"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Design a two-resistor divider",
            "Choose whether to find the output voltage or the lower resistor needed for a target voltage.",
        )

        mode_frame = ctk.CTkFrame(form, fg_color="transparent")
        mode_frame.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(
            mode_frame,
            text="Calculation mode",
            font=app_font(10, "bold"),
            text_color=MUTED,
            anchor="w",
        ).pack(anchor="w", pady=(0, 5))
        self.voltage_mode = ctk.CTkSegmentedButton(
            mode_frame,
            values=["Find Vout", "Find R2"],
            height=34,
            corner_radius=8,
            selected_color=BLUE,
            selected_hover_color="#2563EB",
            unselected_color=INPUT,
            unselected_hover_color=PANEL_LIGHT,
            text_color=TEXT,
            font=app_font(10, "bold"),
            dynamic_resizing=False,
        )
        self.voltage_mode.set("Find Vout")
        self.voltage_mode.pack(anchor="w")

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1, uniform="divider-fields")
        fields.grid_columnconfigure(1, weight=1, uniform="divider-fields")

        input_voltage = self._add_field(
            key, fields, "Input voltage", 0, 0, "e.g. 12", unit="V"
        )
        r1 = self._add_field(
            key, fields, "Upper resistor R1", 0, 1, "e.g. 10", units=RESISTANCE_UNITS
        )
        r2 = self._add_field(
            key,
            fields,
            "Lower resistor R2",
            1,
            0,
            "e.g. 4.7",
            units=RESISTANCE_UNITS,
            columnspan=2,
        )
        target = self._add_field(
            key,
            fields,
            "Desired output voltage",
            1,
            0,
            "e.g. 5",
            unit="V",
            columnspan=2,
        )
        self.voltage_r2_field = r2.frame
        self.voltage_vout_field = target.frame
        self.voltage_vout_field.grid_remove()
        self.voltage_mode.configure(command=self._update_voltage_mode)

        def calculate():
            try:
                vin = input_voltage.value()
                upper = r1.value()
                if self.voltage_mode.get() == "Find Vout":
                    output = voltage_divider(vin, upper, r2.value())
                    ratio = output / vin * 100
                    rows = [
                        ("Output voltage", format_engineering(output, "V")),
                        ("Divider ratio", f"{ratio:.2f} %"),
                    ]
                else:
                    desired = target.value()
                    required = voltage_divider_for_r2(vin, upper, desired)
                    rows = [
                        ("Required R2", format_engineering(required, "Ω")),
                        ("Target output", format_engineering(desired, "V")),
                    ]
                self._show_result(key, rows)
            except CalculatorError as error:
                self._show_error(key, str(error))

        def reset():
            self._clear_fields(key)
            self.voltage_mode.set("Find Vout")
            self._update_voltage_mode("Find Vout")
            self._set_status(f"{TOOL_LOOKUP[key]['title']}  •  inputs cleared", "idle")

        self._add_actions(key, form, calculate, reset)

    def _update_voltage_mode(self, mode):
        if self.voltage_r2_field is None or self.voltage_vout_field is None:
            return
        if mode == "Find Vout":
            self.voltage_vout_field.grid_remove()
            self.voltage_r2_field.grid()
            message = "Enter Vin, R1 and R2 to calculate the output voltage."
        else:
            self.voltage_r2_field.grid_remove()
            self.voltage_vout_field.grid()
            message = "Enter Vin, R1 and a target output voltage to calculate R2."
        self._show_placeholder("voltage_divider", message)
        self._set_status(f"Voltage Divider  •  {mode}", "ready")

    def _build_current_divider_page(self):
        key = "current_divider"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Split current between two resistors",
            "Enter the total current and both parallel resistances. The two branch currents always add to the total.",
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1, uniform="current-fields")
        fields.grid_columnconfigure(1, weight=1, uniform="current-fields")

        total = self._add_field(
            key, fields, "Total current", 0, 0, "e.g. 3", unit="A", columnspan=2
        )
        r1 = self._add_field(
            key, fields, "Resistor R1", 1, 0, "e.g. 100", units=RESISTANCE_UNITS
        )
        r2 = self._add_field(
            key, fields, "Resistor R2", 1, 1, "e.g. 200", units=RESISTANCE_UNITS
        )

        def calculate():
            try:
                result = current_divider(total.value(), r1.value(), r2.value())
                rows = [
                    ("Current through R1", format_engineering(result["i1"], "A")),
                    ("Current through R2", format_engineering(result["i2"], "A")),
                    ("Total current", format_engineering(result["total"], "A")),
                ]
                self._show_result(key, rows)
            except CalculatorError as error:
                self._show_error(key, str(error))

        self._add_actions(key, form, calculate)

    def _build_led_page(self):
        key = "led"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Protect an LED",
            "The calculator finds the series resistance and a conservative power rating. Choose a standard resistor value above the result.",
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1, uniform="led-fields")
        fields.grid_columnconfigure(1, weight=1, uniform="led-fields")

        supply = self._add_field(
            key, fields, "Supply voltage", 0, 0, "e.g. 5", unit="V"
        )
        forward = self._add_field(
            key, fields, "LED forward voltage", 0, 1, "e.g. 2", unit="V"
        )
        current = self._add_field(
            key,
            fields,
            "LED current",
            1,
            0,
            "e.g. 20",
            units=["mA", "A"],
            columnspan=2,
        )
        current.unit_menu.set("mA")

        def calculate():
            try:
                result = led_resistor(supply.value(), forward.value(), current.value())
                rows = [
                    ("Series resistance", format_engineering(result["resistance"], "Ω")),
                    ("Resistor power", format_engineering(result["power"], "W")),
                    (
                        "Recommended rating",
                        format_engineering(result["recommended_power"], "W") + " or higher",
                    ),
                ]
                self._show_result(key, rows)
            except CalculatorError as error:
                self._show_error(key, str(error))

        self._add_actions(key, form, calculate)

    def _build_color_code_page(self):
        key = "color_code"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Read a 3-band resistor",
            "Choose the first digit, second digit and multiplier band. The live preview updates instantly.",
        )

        self.color_menus = []
        self.color_swatches = []

        def update_preview():
            if len(self.color_menus) != 3:
                return
            names = [menu.get() for menu in self.color_menus]
            for swatch, name in zip(self.color_swatches, names):
                swatch.configure(fg_color=COLOR_HEX[name], border_color="#5B6878")
            try:
                value = resistor_color_code(names[0], names[1], names[2])
                self.color_readout.configure(text=format_engineering(value, "Ω"))
            except CalculatorError:
                self.color_readout.configure(text="Invalid code")

        bands = ctk.CTkFrame(form, fg_color="transparent")
        bands.pack(fill="x")
        for column in range(3):
            bands.grid_columnconfigure(column, weight=1, uniform="color-bands")

        labels = ["First band", "Second band", "Multiplier"]
        choices = [
            list(BAND_COLORS.keys()),
            list(BAND_COLORS.keys()),
            list(MULTIPLIER_COLORS.keys()),
        ]
        defaults = ["Brown", "Black", "Red"]
        for column in range(3):
            cell = ctk.CTkFrame(bands, fg_color="transparent")
            cell.grid(row=0, column=column, sticky="ew", padx=4, pady=(0, 12))
            ctk.CTkLabel(
                cell,
                text=labels[column],
                font=app_font(10, "bold"),
                text_color=TEXT,
                anchor="w",
            ).pack(fill="x", pady=(0, 5))
            menu = ctk.CTkOptionMenu(
                cell,
                values=choices[column],
                width=124,
                height=39,
                corner_radius=9,
                fg_color=INPUT,
                button_color=INPUT,
                button_hover_color=PANEL_LIGHT,
                dropdown_fg_color=PANEL,
                dropdown_hover_color=UNIT_BG,
                dropdown_text_color=TEXT,
                text_color=TEXT,
                font=app_font(10, "bold"),
                dropdown_font=app_font(10),
                anchor="center",
                dynamic_resizing=False,
                command=lambda _value: update_preview(),
            )
            menu.pack(fill="x")
            menu.set(defaults[column])
            self.color_menus.append(menu)

        preview = ctk.CTkFrame(
            form,
            fg_color=INPUT,
            corner_radius=12,
            border_width=1,
            border_color=BORDER,
        )
        preview.pack(fill="x", pady=(0, 14))
        ctk.CTkLabel(
            preview,
            text="LIVE BAND PREVIEW",
            font=app_font(8, "bold"),
            text_color=MUTED,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(10, 7))

        preview_row = ctk.CTkFrame(preview, fg_color="transparent")
        preview_row.pack(fill="x", padx=14)
        for _ in range(3):
            swatch = ctk.CTkFrame(
                preview_row,
                width=72,
                height=25,
                corner_radius=7,
                border_width=1,
                border_color=BORDER,
            )
            swatch.pack(side="left", padx=(0, 7))
            swatch.pack_propagate(False)
            self.color_swatches.append(swatch)

        self.color_readout = ctk.CTkLabel(
            preview,
            text="-- Ω",
            font=app_font(17, "bold"),
            text_color=ACCENT,
            anchor="w",
        )
        self.color_readout.pack(fill="x", padx=14, pady=(10, 12))
        update_preview()

        def calculate():
            try:
                names = [menu.get() for menu in self.color_menus]
                value = resistor_color_code(names[0], names[1], names[2])
                rows = [
                    ("Resistance", format_engineering(value, "Ω")),
                    ("Band sequence", " • ".join(names)),
                ]
                self._show_result(
                    key,
                    rows,
                    "This is a 3-band code. A fourth tolerance band is not included.",
                )
            except CalculatorError as error:
                self._show_error(key, str(error))

        def reset():
            for menu, default in zip(self.color_menus, defaults):
                menu.set(default)
            update_preview()
            self._show_placeholder(key, "Choose three bands and press Calculate.")
            self._set_status(f"{TOOL_LOOKUP[key]['title']}  •  inputs cleared", "idle")

        self._add_actions(key, form, calculate, reset)

    def _build_timer_page(self):
        key = "timer"
        _page, form = self._calculator_shell(key)
        self._form_intro(
            form,
            "Configure a 555 astable timer",
            "Enter both timing resistors and the timing capacitor. The output frequency and duty cycle are calculated below.",
        )

        fields = ctk.CTkFrame(form, fg_color="transparent")
        fields.pack(fill="x")
        fields.grid_columnconfigure(0, weight=1, uniform="timer-fields")
        fields.grid_columnconfigure(1, weight=1, uniform="timer-fields")

        r1 = self._add_field(
            key, fields, "Timing resistor R1", 0, 0, "e.g. 1", units=RESISTANCE_UNITS
        )
        r2 = self._add_field(
            key, fields, "Timing resistor R2", 0, 1, "e.g. 10", units=RESISTANCE_UNITS
        )
        capacitance = self._add_field(
            key,
            fields,
            "Timing capacitor",
            1,
            0,
            "e.g. 10",
            units=CAPACITANCE_UNITS,
            columnspan=2,
        )
        capacitance.unit_menu.set("µF")

        def calculate():
            try:
                result = timer_555(r1.value(), r2.value(), capacitance.value())
                rows = [
                    ("ON time", format_engineering(result["on_time"], "s")),
                    ("OFF time", format_engineering(result["off_time"], "s")),
                    ("Frequency", format_engineering(result["frequency"], "Hz")),
                    ("Duty cycle", format_engineering(result["duty_cycle"], "%")),
                ]
                self._show_result(key, rows)
            except CalculatorError as error:
                self._show_error(key, str(error))

        self._add_actions(key, form, calculate)


def _configure_tcl_fallback():
    """Use a known-good Tcl runtime when a Windows Python build is missing one."""
    candidates = [
        (
            r"C:\Program Files\AVR Programmer\_internal\_tcl_data",
            r"C:\Program Files\AVR Programmer\_internal\_tk_data",
        ),
    ]
    for tcl_path, tk_path in candidates:
        if os.path.isdir(tcl_path) and os.path.isdir(tk_path):
            os.environ["TCL_LIBRARY"] = tcl_path
            os.environ["TK_LIBRARY"] = tk_path
            return True
    return False


def run():
    """Start the desktop application."""
    try:
        app = ElectronicsCalculatorApp()
    except tk.TclError:
        if not _configure_tcl_fallback():
            raise
        app = ElectronicsCalculatorApp()
    app.mainloop()


if __name__ == "__main__":
    run()
