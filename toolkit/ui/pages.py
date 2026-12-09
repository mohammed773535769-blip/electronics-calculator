"""Application pages for the Engineering Toolkit."""

from __future__ import annotations

import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox
import webbrowser

import customtkinter as ctk

from calculators import CalculatorError
from toolkit.catalog import (
    ALL_TOOLS,
    CATEGORY_INFO,
    CATEGORY_ORDER,
    TOOL_BY_KEY,
    category_title,
    search_tools,
    tools_for_category,
)
from toolkit.exports import export_history_csv, export_result_pdf, result_to_text
from toolkit.reference import REFERENCE_BY_KEY, REFERENCE_TOPICS, reference_sections
from toolkit.paths import user_export_dir
from toolkit.ui.theme import display, font, mono
from toolkit.ui.tool_inputs import collect_tool_inputs, is_field_visible
from toolkit.ui.widgets import (
    ColorSwatch,
    EmptyState,
    IconBadge,
    MetricCard,
    ToolCard,
    VisualPanel,
    bind_click_tree,
    clear_children,
)
from toolkit.units import UNIT_GROUPS


def _scroll(parent, colors, **kwargs):
    return ctk.CTkScrollableFrame(
        parent,
        fg_color="transparent",
        scrollbar_fg_color=colors["panel"],
        scrollbar_button_color=colors["scroll"],
        scrollbar_button_hover_color=colors["scroll_hover"],
        **kwargs,
    )


def _label(parent, text, colors, size=11, weight="normal", color=None, **kwargs):
    custom_font = kwargs.pop("font", None)
    return ctk.CTkLabel(
        parent,
        text=text,
        font=custom_font or font(size, weight),
        text_color=color or colors["text"],
        **kwargs,
    )


def _pill(parent, text, colors, color=None, bg=None):
    color = color or colors["blue"]
    bg = bg or colors["blue_soft"]
    return ctk.CTkLabel(
        parent,
        text=text,
        font=font(9, "bold"),
        text_color=color,
        fg_color=bg,
        corner_radius=6,
        padx=8,
        pady=3,
    )


def _primary_button(parent, text, command, colors, width=150):
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        height=38,
        corner_radius=9,
        fg_color=colors["accent"],
        hover_color=colors["accent_hover"],
        text_color="#06231C" if colors["name"] == "dark" else "#FFFFFF",
        font=font(10.5, "bold"),
    )


def _secondary_button(parent, text, command, colors, width=110):
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        height=34,
        corner_radius=8,
        fg_color="transparent",
        hover_color=colors["card_hover"],
        border_width=1,
        border_color=colors["border_strong"],
        text_color=colors["text"],
        font=font(10, "bold"),
    )


def _page_header(parent, colors, eyebrow, title, subtitle, extra=None):
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    frame.pack(fill="x", padx=24, pady=(22, 14))
    line = ctk.CTkFrame(frame, fg_color="transparent")
    line.pack(fill="x")
    text_box = ctk.CTkFrame(line, fg_color="transparent")
    text_box.pack(side="left", fill="x", expand=True)
    _label(text_box, eyebrow.upper(), colors, 9, "bold", colors["accent"], anchor="w").pack(fill="x")
    _label(text_box, title, colors, 24, "bold", anchor="w").pack(fill="x", pady=(2, 0))
    if subtitle:
        _label(
            text_box,
            subtitle,
            colors,
            10.5,
            color=colors["muted"],
            justify="left",
            anchor="w",
            wraplength=760,
        ).pack(fill="x", pady=(5, 0))
    if extra:
        extra(line)
    return frame


class BasePage(ctk.CTkFrame):
    def __init__(self, master, app, title):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.colors = app.colors
        self.page_title = title


class DashboardPage(BasePage):
    def __init__(self, master, app, query=""):
        super().__init__(master, app, "Search results" if query else "Dashboard")
        self.query = query.strip()
        self.search_var = app.search_var
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.scroll = _scroll(self, self.colors)
        self.scroll.pack(fill="both", expand=True)
        self._build_header()
        self.content = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        self.render_content(self.query)

    def _build_header(self):
        colors = self.colors
        head = ctk.CTkFrame(self.scroll, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(22, 12))

        top = ctk.CTkFrame(head, fg_color="transparent")
        top.pack(fill="x")
        title_box = ctk.CTkFrame(top, fg_color="transparent")
        title_box.pack(side="left", fill="x", expand=True)
        _label(title_box, "ENGINEERING WORKSPACE", colors, 9, "bold", colors["accent"], anchor="w").pack(fill="x")
        _label(title_box, "Electronics Calculator", colors, 28, "bold", anchor="w").pack(fill="x", pady=(2, 0))
        _label(
            title_box,
            "Practical circuit math, component references, and embedded-systems tools in one offline desktop workspace.",
            colors,
            10.5,
            color=colors["muted"],
            justify="left",
            anchor="w",
            wraplength=760,
        ).pack(fill="x", pady=(5, 0))

        profile = ctk.CTkFrame(top, fg_color=colors["accent_soft"], corner_radius=10)
        profile.pack(side="right", padx=(18, 0))
        ctk.CTkLabel(profile, text="EC", font=font(15, "bold"), text_color=colors["accent"]).pack(padx=14, pady=(9, 0))
        ctk.CTkLabel(profile, text="OFFLINE READY", font=font(8, "bold"), text_color=colors["muted"]).pack(padx=14, pady=(0, 9))

        search_row = ctk.CTkFrame(head, fg_color=colors["panel"], corner_radius=12, border_width=1, border_color=colors["border"])
        search_row.pack(fill="x", pady=(18, 0))
        ctk.CTkLabel(search_row, text="Search", font=font(10, "bold"), text_color=colors["accent"]).pack(side="left", padx=(15, 8), pady=8)
        self.search_entry = ctk.CTkEntry(
            search_row,
            textvariable=self.search_var,
            placeholder_text="Search calculators, references, or a concept such as UART, op-amp, wire…",
            height=42,
            corner_radius=9,
            fg_color=colors["input"],
            border_color=colors["input"],
            text_color=colors["text"],
            placeholder_text_color=colors["muted"],
            font=font(11),
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 12), pady=8)
        _pill(search_row, "SEARCH", colors, colors["accent"], colors["accent_soft"]).pack(side="right", padx=(0, 15))

    def set_search(self, query):
        query = query.strip()
        if query == self.query:
            return
        self.query = query
        self.page_title = "Search results" if query else "Dashboard"
        self.app.set_page_title(self.page_title)
        self.render_content(query)

    def render_content(self, query):
        clear_children(self.content)
        if query:
            self._render_search(query)
        else:
            self._render_home()

    def _render_home(self):
        colors = self.colors
        hero = ctk.CTkFrame(self.content, corner_radius=16, fg_color=colors["panel"], border_width=1, border_color=colors["border"])
        hero.pack(fill="x", pady=(0, 18))
        hero_inner = ctk.CTkFrame(hero, fg_color="transparent")
        hero_inner.pack(fill="x", padx=18, pady=17)
        _label(hero_inner, "Build with confidence", colors, 17, "bold", anchor="w").pack(fill="x")
        _label(
            hero_inner,
            "Every result includes units, formulas, assumptions, and a step-by-step check. History and favorites are stored locally in SQLite.",
            colors,
            10,
            color=colors["muted"],
            anchor="w",
            justify="left",
            wraplength=760,
        ).pack(fill="x", pady=(4, 14))
        metrics = ctk.CTkFrame(hero_inner, fg_color="transparent")
        metrics.pack(fill="x")
        for col in range(4):
            metrics.grid_columnconfigure(col, weight=1, uniform="metric")
        MetricCard(metrics, colors, len(ALL_TOOLS), "TOOLS & REFERENCES").grid(row=0, column=0, sticky="ew", padx=(0, 6))
        MetricCard(metrics, colors, len(REFERENCE_TOPICS), "REFERENCE TOPICS", colors["blue"]).grid(row=0, column=1, sticky="ew", padx=6)
        MetricCard(metrics, colors, self.app.db.component_count(), "LOCAL COMPONENTS", colors["blue"]).grid(row=0, column=2, sticky="ew", padx=6)
        MetricCard(metrics, colors, self.app.db.history_count(), "SAVED CALCULATIONS", colors["accent"]).grid(row=0, column=3, sticky="ew", padx=(6, 0))

        favorites = self.app.db.favorite_keys()
        if favorites:
            self._section_heading("Favorites", "Your pinned calculators", "★")
            grid = self._card_grid()
            count = 0
            for tool in ALL_TOOLS:
                if tool.key in favorites:
                    self._tool_card(grid, tool, count)
                    count += 1

        self._section_heading("Tools by category", "Choose a discipline, then open a calculator", "▦")
        grid = ctk.CTkFrame(self.content, fg_color="transparent")
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1, uniform="category")
        grid.grid_columnconfigure(1, weight=1, uniform="category")
        for index, category in enumerate(CATEGORY_ORDER):
            self._category_card(grid, category, index % 2, index // 2)

        self._section_heading("Workspace", "Local tools that keep your work organized", "⌂")
        actions = ctk.CTkFrame(self.content, fg_color="transparent")
        actions.pack(fill="x", pady=(0, 8))
        for col in range(3):
            actions.grid_columnconfigure(col, weight=1, uniform="action")
        self._action_card(actions, 0, "◈", "Favorites", "Pin the calculators you use most.", "favorites")
        self._action_card(actions, 1, "◷", "Calculation history", "Review, copy, or export past results.", "history")
        self._action_card(actions, 2, "▤", "Engineering reference", "Formulas, symbols, ICs, and unit tables.", "reference")

    def _render_search(self, query):
        colors = self.colors
        results = search_tools(query)
        head = ctk.CTkFrame(self.content, fg_color="transparent")
        head.pack(fill="x", pady=(0, 12))
        _label(head, f'Results for "{query}"', colors, 18, "bold", anchor="w").pack(side="left")
        _pill(head, f"{len(results)} matches", colors, colors["accent"], colors["accent_soft"]).pack(side="right")
        if not results:
            EmptyState(
                self.content,
                colors,
                "No tools found",
                "Try a shorter term such as resistor, timer, UART, ADC, gain, or wire.",
                "⌕",
            ).pack(fill="x")
            return
        grid = self._card_grid()
        for index, tool in enumerate(results):
            self._tool_card(grid, tool, index)

    def _section_heading(self, title, subtitle, icon):
        colors = self.colors
        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(fill="x", pady=(8, 8))
        _label(row, icon, colors, 15, "bold", colors["accent"]).pack(side="left", padx=(0, 8))
        _label(row, title, colors, 15, "bold", anchor="w").pack(side="left")
        _label(row, subtitle, colors, 9.5, color=colors["muted"]).pack(side="right")

    def _card_grid(self):
        grid = ctk.CTkFrame(self.content, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 12))
        grid.grid_columnconfigure(0, weight=1, uniform="tool")
        grid.grid_columnconfigure(1, weight=1, uniform="tool")
        return grid

    def _tool_card(self, grid, tool, index):
        card = ToolCard(grid, self.app, tool, lambda key=tool.key: self.app.show_tool(key))
        card.grid(
            row=index // 2,
            column=index % 2,
            sticky="nsew",
            padx=(0, 7) if index % 2 == 0 else (7, 0),
            pady=7,
        )

    def _category_card(self, grid, category, column, row):
        colors = self.colors
        info = CATEGORY_INFO[category]
        count = len(tools_for_category(category))
        card = ctk.CTkFrame(grid, corner_radius=14, fg_color=colors["card"], border_width=1, border_color=colors["border"])
        card._theme_colors = colors
        card.grid(row=row, column=column, sticky="nsew", padx=(0, 7) if column == 0 else (7, 0), pady=7)
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=14)
        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x")
        IconBadge(top, colors, info["icon"], size=42).pack(side="left", padx=(0, 11))
        text = ctk.CTkFrame(top, fg_color="transparent")
        text.pack(side="left", fill="x", expand=True)
        _label(text, info["title"], colors, 14, "bold", anchor="w").pack(fill="x")
        _label(text, f"{count} tools", colors, 9, "bold", colors["accent"], anchor="w").pack(fill="x")
        _label(
            body,
            info["description"],
            colors,
            10,
            color=colors["muted"],
            justify="left",
            anchor="w",
            wraplength=460,
        ).pack(fill="x", pady=(10, 9))
        names = "  •  ".join(tool.title for tool in tools_for_category(category)[:3])
        _label(body, names, colors, 9, color=colors["blue"], anchor="w", justify="left", wraplength=460).pack(fill="x")
        bind_click_tree(card, lambda cat=category: self.app.show_category(cat))

    def _action_card(self, parent, column, icon, title, message, route):
        colors = self.colors
        card = ctk.CTkFrame(parent, corner_radius=12, fg_color=colors["card"], border_width=1, border_color=colors["border"])
        card._theme_colors = colors
        card.grid(row=0, column=column, sticky="ew", padx=(0, 6) if column == 0 else (6, 0) if column == 1 else (6, 0))
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=12)
        _label(body, icon, colors, 18, "bold", colors["accent"], anchor="w").pack(fill="x")
        _label(body, title, colors, 12, "bold", anchor="w").pack(fill="x", pady=(6, 0))
        _label(body, message, colors, 9.5, color=colors["muted"], anchor="w", justify="left", wraplength=250).pack(fill="x", pady=(3, 0))
        commands = {
            "favorites": self.app.show_favorites,
            "history": self.app.show_history,
            "reference": self.app.show_reference,
        }
        bind_click_tree(card, commands[route])


class CategoryPage(BasePage):
    def __init__(self, master, app, category):
        super().__init__(master, app, category_title(category))
        self.category = category
        self.scroll = _scroll(self, self.colors)
        self.scroll.pack(fill="both", expand=True)
        info = CATEGORY_INFO.get(category, {})
        _page_header(
            self.scroll,
            self.colors,
            "Tool category",
            info.get("title", category_title(category)),
            info.get("description", ""),
        )
        tools = tools_for_category(category)
        _label(
            self.scroll,
            f"{len(tools)} tools in this section",
            self.colors,
            10,
            color=self.colors["muted"],
        ).pack(fill="x", padx=25, pady=(0, 8))
        grid = ctk.CTkFrame(self.scroll, fg_color="transparent")
        grid.pack(fill="x", padx=24, pady=(0, 24))
        grid.grid_columnconfigure(0, weight=1, uniform="tool")
        grid.grid_columnconfigure(1, weight=1, uniform="tool")
        for index, tool in enumerate(tools):
            card = ToolCard(grid, self.app, tool, lambda key=tool.key: self.app.show_tool(key))
            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=(0, 7) if index % 2 == 0 else (7, 0),
                pady=7,
            )


class ToolPage(BasePage):
    """One reusable form/result page for every calculator in the catalog."""

    def __init__(self, master, app, tool):
        super().__init__(master, app, tool.title)
        self.tool = tool
        self.widgets = {}
        self.last_result = None
        self.last_inputs = {}
        self.last_display_inputs = {}
        self.last_draw_values = {}
        self._preview_job = None
        self._destroyed = False
        self._favorite = app.db.is_favorite(tool.key)

        self.scroll = _scroll(self, self.colors)
        self.scroll.pack(fill="both", expand=True)
        self._build_header()
        self._build_body()
        self._refresh_layout()
        if tool.key == "unit_converter":
            self._refresh_converter_units("Voltage")
        self._show_result(None)
        self._schedule_preview(320)

    def _build_header(self):
        colors = self.colors
        head = ctk.CTkFrame(self.scroll, fg_color="transparent")
        head.pack(fill="x", padx=24, pady=(20, 12))
        crumb = ctk.CTkFrame(head, fg_color="transparent")
        crumb.pack(fill="x")
        back = ctk.CTkButton(
            crumb,
            text="← Dashboard",
            command=self.app.show_dashboard,
            width=104,
            height=28,
            corner_radius=7,
            fg_color="transparent",
            hover_color=colors["card_hover"],
            text_color=colors["muted"],
            font=font(9.5, "bold"),
            anchor="w",
        )
        back.pack(side="left")
        _label(
            crumb,
            f"/ {category_title(self.tool.category)} / {self.tool.title}",
            colors,
            9,
            color=colors["muted"],
            anchor="w",
        ).pack(side="left", padx=(4, 0))

        title_row = ctk.CTkFrame(head, fg_color="transparent")
        title_row.pack(fill="x", pady=(12, 0))
        IconBadge(title_row, colors, self.tool.icon, size=52).pack(side="left", padx=(0, 14))
        text = ctk.CTkFrame(title_row, fg_color="transparent")
        text.pack(side="left", fill="x", expand=True)
        _label(text, self.tool.title, colors, 24, "bold", anchor="w").pack(fill="x")
        _label(
            text,
            self.tool.description,
            colors,
            10.5,
            color=colors["muted"],
            anchor="w",
            justify="left",
            wraplength=760,
        ).pack(fill="x", pady=(3, 0))

        self.favorite_button = ctk.CTkButton(
            title_row,
            text="★  Favorited" if self._favorite else "☆  Add favorite",
            command=self._toggle_favorite,
            width=132,
            height=34,
            corner_radius=8,
            fg_color=colors["accent_soft"] if self._favorite else "transparent",
            hover_color=colors["card_hover"],
            border_width=1,
            border_color=colors["border_strong"],
            text_color=colors["accent"] if self._favorite else colors["muted"],
            font=font(9.5, "bold"),
        )
        self.favorite_button.pack(side="right", padx=(14, 0), anchor="n")

        meta = ctk.CTkFrame(head, fg_color="transparent")
        meta.pack(fill="x", pady=(12, 0))
        _pill(meta, category_title(self.tool.category), colors, colors["blue"], colors["blue_soft"]).pack(side="left")
        if self.tool.visual:
            _pill(meta, "LIVE DIAGRAM", colors, colors["accent"], colors["accent_soft"]).pack(side="left", padx=(7, 0))
        _label(meta, self.tool.formula, colors, 9, color=colors["muted"], anchor="w").pack(side="right", fill="x", expand=True, padx=(14, 0))

    def _build_body(self):
        colors = self.colors
        self.body = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        if self.tool.visual:
            self.body.grid_columnconfigure(0, weight=3, uniform="main-body")
            self.body.grid_columnconfigure(1, weight=2, uniform="main-body")
        else:
            self.body.grid_columnconfigure(0, weight=1)

        self.inputs_card = ctk.CTkFrame(
            self.body,
            corner_radius=14,
            fg_color=colors["card"],
            border_width=1,
            border_color=colors["border"],
        )
        self.inputs_card.grid(row=0, column=0, sticky="new", padx=(0, 8) if self.tool.visual else 0)
        self._build_inputs(self.inputs_card)

        self.result_card = ctk.CTkFrame(
            self.body,
            corner_radius=14,
            fg_color=colors["result_bg"],
            border_width=1,
            border_color=colors["result_border"],
        )
        self.result_card.grid(row=1, column=0, sticky="new", padx=(0, 8) if self.tool.visual else 0, pady=(14, 0))
        self.result_content = ctk.CTkFrame(self.result_card, fg_color="transparent")
        self.result_content.pack(fill="both", expand=True, padx=18, pady=16)

        self.visual_panel = None
        if self.tool.visual:
            self.visual_panel = VisualPanel(self.body, self.app, self.tool.visual, "Live circuit preview")
            self.visual_panel.grid(row=0, column=1, rowspan=2, sticky="new", padx=(8, 0))

    def _build_inputs(self, parent):
        colors = self.colors
        head = ctk.CTkFrame(parent, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(15, 5))
        left = ctk.CTkFrame(head, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        _label(left, "INPUTS", colors, 9, "bold", colors["accent"], anchor="w").pack(fill="x")
        _label(left, "Enter component values and units", colors, 13, "bold", anchor="w").pack(fill="x", pady=(2, 0))
        _label(head, "* required", colors, 8.5, color=colors["muted"]).pack(side="right")

        self.fields_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.fields_frame.pack(fill="x", padx=12, pady=(7, 3))
        self.fields_frame.grid_columnconfigure(0, weight=1, uniform="form")
        self.fields_frame.grid_columnconfigure(1, weight=1, uniform="form")

        for field_spec in self.tool.fields:
            self._build_field(field_spec)

        self.error_label = ctk.CTkLabel(
            parent,
            text="",
            font=font(9.5),
            text_color=colors["red"],
            anchor="w",
            justify="left",
            wraplength=500,
        )
        self.error_label.pack(fill="x", padx=18, pady=(3, 0))

        actions = ctk.CTkFrame(parent, fg_color="transparent")
        actions.pack(fill="x", padx=18, pady=(10, 16))
        _primary_button(actions, "Calculate", self.calculate, colors, width=152).pack(side="left")
        _secondary_button(actions, "Reset", self.reset, colors, width=88).pack(side="left", padx=(8, 0))
        _label(
            actions,
            "Results update live; Calculate saves to history.",
            colors,
            8.5,
            color=colors["muted"],
            anchor="e",
        ).pack(side="right", fill="x", expand=True, padx=(12, 0))

    def _build_field(self, field_spec):
        colors = self.colors
        frame = ctk.CTkFrame(self.fields_frame, fg_color="transparent")
        label = field_spec.label + (" *" if field_spec.required else "  (optional)")
        _label(frame, label, colors, 9.5, "bold", colors["muted"], anchor="w").pack(fill="x", pady=(0, 4))

        control = ctk.CTkFrame(frame, fg_color="transparent")
        control.pack(fill="x")
        record = {"frame": frame, "field": field_spec}

        if field_spec.kind in ("choice", "color"):
            values = list(field_spec.choices)
            option = ctk.CTkOptionMenu(
                control,
                values=values,
                command=lambda value, key=field_spec.key: self._on_choice_change(key, value),
                height=36,
                corner_radius=8,
                fg_color=colors["input"],
                button_color=colors["border"],
                button_hover_color=colors["border_strong"],
                dropdown_fg_color=colors["panel"],
                dropdown_hover_color=colors["accent_soft"],
                text_color=colors["text"],
                dropdown_text_color=colors["text"],
                font=font(10.5),
                dropdown_font=font(10),
                dynamic_resizing=False,
            )
            default = field_spec.default if field_spec.default in values else (values[0] if values else "")
            if default:
                option.set(default)
            if field_spec.kind == "color":
                option.pack(side="left", fill="x", expand=True)
                swatch = ColorSwatch(control, default)
                swatch.pack(side="right", padx=(7, 0))
                record["swatch"] = swatch
            else:
                option.pack(fill="x")
            record["option"] = option
        else:
            entry = ctk.CTkEntry(
                control,
                height=36,
                corner_radius=8,
                fg_color=colors["input"],
                border_color=colors["border"],
                text_color=colors["text"],
                placeholder_text=field_spec.placeholder,
                placeholder_text_color=colors["muted"],
                font=font(10.5),
            )
            if field_spec.default:
                entry.insert(0, field_spec.default)
            entry.bind("<KeyRelease>", lambda _event: self._queue_preview(420))
            entry.pack(side="left", fill="x", expand=True)
            record["entry"] = entry
            if field_spec.units:
                unit_values = list(field_spec.units)
                unit_default = field_spec.default_unit if field_spec.default_unit in unit_values else unit_values[0]
                unit_menu = ctk.CTkOptionMenu(
                    control,
                    values=unit_values,
                    command=lambda _value: self._queue_preview(250),
                    width=82,
                    height=36,
                    corner_radius=8,
                    fg_color=colors["card_alt"],
                    button_color=colors["border"],
                    button_hover_color=colors["border_strong"],
                    dropdown_fg_color=colors["panel"],
                    dropdown_hover_color=colors["accent_soft"],
                    text_color=colors["text"],
                    dropdown_text_color=colors["text"],
                    font=font(9.5, "bold"),
                    dropdown_font=font(9.5),
                    dynamic_resizing=False,
                )
                unit_menu.set(unit_default)
                unit_menu.pack(side="right", padx=(7, 0))
                record["unit_menu"] = unit_menu

        if field_spec.hint:
            _label(
                frame,
                field_spec.hint,
                colors,
                8.5,
                color=colors["muted"],
                anchor="w",
                justify="left",
                wraplength=480,
            ).pack(fill="x", pady=(4, 0))
        self.widgets[field_spec.key] = record

    def _current_choices(self):
        choices = {}
        for field_spec in self.tool.fields:
            record = self.widgets[field_spec.key]
            if "option" in record:
                choices[field_spec.key] = record["option"].get()
            elif field_spec.kind in ("choice", "color"):
                choices[field_spec.key] = field_spec.default
        return choices

    def _refresh_layout(self):
        for record in self.widgets.values():
            record["frame"].grid_forget()
        choices = self._current_choices()
        row = 0
        column = 0
        for field_spec in self.tool.fields:
            if not is_field_visible(field_spec, choices):
                continue
            frame = self.widgets[field_spec.key]["frame"]
            if field_spec.full_width:
                if column == 1:
                    row += 1
                    column = 0
                frame.grid(row=row, column=0, columnspan=2, sticky="ew", padx=5, pady=6)
                row += 1
            else:
                frame.grid(row=row, column=column, sticky="ew", padx=5, pady=6)
                column += 1
                if column == 2:
                    column = 0
                    row += 1

    def _on_choice_change(self, key, value):
        record = self.widgets.get(key)
        if record and "swatch" in record:
            record["swatch"].set_color(value)
        if self.tool.key == "unit_converter" and key == "quantity":
            self._refresh_converter_units(value)
        self._refresh_layout()
        self.error_label.configure(text="")
        self._schedule_preview(110 if record and "swatch" in record else 260)

    def _refresh_converter_units(self, quantity):
        units = list(UNIT_GROUPS.get(quantity, []))
        if not units:
            return
        for key in ("from_unit", "to_unit"):
            record = self.widgets.get(key)
            if not record or "option" not in record:
                continue
            option = record["option"]
            option.configure(values=units)
            if option.get() not in units:
                option.set(units[0])
        from_option = self.widgets["from_unit"]["option"]
        to_option = self.widgets["to_unit"]["option"]
        if from_option.get() == to_option.get() and len(units) > 1:
            to_option.set(units[1] if from_option.get() == units[0] else units[0])


    def _read_form(self):
        raw_values = {}
        units = {}
        choices = {}
        for field_spec in self.tool.fields:
            record = self.widgets[field_spec.key]
            if field_spec.kind in ("number", "int", "text", "list"):
                raw_values[field_spec.key] = record["entry"].get()
                if "unit_menu" in record:
                    units[field_spec.key] = record["unit_menu"].get()
            elif field_spec.kind in ("choice", "color"):
                choices[field_spec.key] = record["option"].get()
        return collect_tool_inputs(self.tool, raw_values, units, choices)

    def _toggle_favorite(self):
        active = self.app.db.toggle_favorite(self.tool.key)
        colors = self.colors
        self.favorite_button.configure(
            text="★  Favorited" if active else "☆  Add favorite",
            fg_color=colors["accent_soft"] if active else "transparent",
            text_color=colors["accent"] if active else colors["muted"],
        )
        self.app.set_status(
            f"{self.tool.title} • {'added to' if active else 'removed from'} favorites",
            "ready" if active else "info",
        )

    def _schedule_preview(self, delay=420):
        if self._destroyed:
            return
        if self._preview_job is not None:
            try:
                self.after_cancel(self._preview_job)
            except Exception:
                pass
        self._preview_job = self.after(delay, self._auto_preview)

    def _auto_preview(self):
        self._preview_job = None
        if self._destroyed:
            return
        try:
            inputs, display_inputs = self._read_form()
            result = self.tool.calculate(inputs, {"source": "preview"})
        except (CalculatorError, ValueError, ZeroDivisionError):
            return
        except Exception:
            return
        self.last_result = result
        self.last_inputs = inputs
        self.last_display_inputs = display_inputs
        self.last_draw_values = {**inputs, **(result.values or {})}
        self._show_result(result, preview=True)
        if self.visual_panel:
            self.visual_panel.render(self.last_draw_values)
        self.app.set_status(f"{self.tool.title} • live preview updated", "info")

    def calculate(self):
        self.error_label.configure(text="")
        if self._preview_job is not None:
            try:
                self.after_cancel(self._preview_job)
            except Exception:
                pass
            self._preview_job = None
        try:
            inputs, display_inputs = self._read_form()
            result = self.tool.calculate(inputs, {"source": "ui"})
        except CalculatorError as error:
            self._show_error(str(error))
            return
        except (ValueError, ZeroDivisionError) as error:
            self._show_error(str(error))
            return
        except Exception as error:
            self._show_error(f"Calculation failed: {error}")
            return

        self.last_result = result
        self.last_inputs = inputs
        self.last_display_inputs = display_inputs
        self.last_draw_values = {**inputs, **(result.values or {})}
        self._show_result(result, preview=False)
        if self.visual_panel:
            self.visual_panel.render(self.last_draw_values)
        try:
            self.app.db.add_history(
                self.tool.key,
                self.tool.title,
                result.summary,
                display_inputs,
                result,
            )
        except Exception as error:
            self._show_error(f"Result calculated, but history could not be saved: {error}")
            return
        self.app.set_status(f"{self.tool.title} • calculated and saved to history", "ready")

    def _show_error(self, message):
        self.error_label.configure(text=message)
        self.app.set_status(f"{self.tool.title} • {message}", "error")

    def reset(self):
        if self._preview_job is not None:
            try:
                self.after_cancel(self._preview_job)
            except Exception:
                pass
            self._preview_job = None
        self.error_label.configure(text="")
        for field_spec in self.tool.fields:
            record = self.widgets[field_spec.key]
            if field_spec.kind in ("choice", "color"):
                option = record["option"]
                choices = list(field_spec.choices)
                default = field_spec.default if field_spec.default in choices else (choices[0] if choices else "")
                if default:
                    option.set(default)
                if "swatch" in record:
                    record["swatch"].set_color(default)
            else:
                entry = record["entry"]
                entry.delete(0, "end")
                if field_spec.default:
                    entry.insert(0, field_spec.default)
                if "unit_menu" in record:
                    unit_values = list(field_spec.units)
                    default_unit = field_spec.default_unit if field_spec.default_unit in unit_values else unit_values[0]
                    record["unit_menu"].set(default_unit)
        self.last_result = None
        self.last_inputs = {}
        self.last_display_inputs = {}
        self.last_draw_values = {}
        if self.tool.key == "unit_converter":
            quantity = self.widgets["quantity"]["option"].get()
            self._refresh_converter_units(quantity)
        self._refresh_layout()
        self._show_result(None)
        if self.visual_panel:
            self.visual_panel.render({})
        self.app.set_status(f"{self.tool.title} • inputs reset", "info")
        self._schedule_preview(320)

    def _show_result(self, result, preview=False):
        colors = self.colors
        clear_children(self.result_content)

        if result is None:
            _label(self.result_content, "RESULT", colors, 9, "bold", colors["accent"], anchor="w").pack(fill="x")
            _label(self.result_content, "Ready to calculate", colors, 18, "bold", anchor="w").pack(fill="x", pady=(7, 0))
            _label(
                self.result_content,
                "Enter the required values. A live preview appears as soon as the inputs are valid; Calculate stores the result in local history.",
                colors,
                10,
                color=colors["muted"],
                anchor="w",
                justify="left",
                wraplength=540,
            ).pack(fill="x", pady=(5, 12))
            _label(
                self.result_content,
                f"Formula   {self.tool.formula}",
                colors,
                9,
                color=colors["text"],
                fg_color=colors["card"],
                corner_radius=8,
                anchor="w",
                justify="left",
                wraplength=520,
                padx=10,
                pady=9,
            ).pack(fill="x")
            return

        top = ctk.CTkFrame(self.result_content, fg_color="transparent")
        top.pack(fill="x")
        _label(top, "RESULT", colors, 9, "bold", colors["accent"], anchor="w").pack(side="left")
        if preview:
            _pill(top, "LIVE PREVIEW", colors, colors["blue"], colors["blue_soft"]).pack(side="right")
        else:
            _pill(top, "SAVED TO HISTORY", colors, colors["accent"], colors["accent_soft"]).pack(side="right")

        _label(
            self.result_content,
            result.summary,
            colors,
            18,
            "bold",
            anchor="w",
            justify="left",
            wraplength=540,
        ).pack(fill="x", pady=(8, 11))

        if result.rows:
            for index, (label, value) in enumerate(result.rows):
                row = ctk.CTkFrame(
                    self.result_content,
                    fg_color=colors["card_alt"] if index % 2 == 0 else colors["card"],
                    corner_radius=7,
                )
                row.pack(fill="x", pady=2)
                _label(row, label, colors, 9.5, color=colors["muted"], anchor="w").pack(side="left", padx=10, pady=6)
                _label(
                    row,
                    str(value),
                    colors,
                    10,
                    "bold",
                    colors["text"],
                    anchor="e",
                    justify="right",
                    wraplength=280,
                    font=mono(9.5, "bold"),
                ).pack(side="right", padx=10, pady=6)

        if result.steps:
            _label(self.result_content, "STEP-BY-STEP", colors, 8.5, "bold", colors["blue"], anchor="w").pack(fill="x", pady=(13, 4))
            for index, step in enumerate(result.steps, start=1):
                _label(
                    self.result_content,
                    f"{index}.  {step}",
                    colors,
                    9.5,
                    color=colors["text"],
                    anchor="w",
                    justify="left",
                    wraplength=535,
                ).pack(fill="x", pady=1)

        _label(self.result_content, "ENGINEERING FORMULA", colors, 8.5, "bold", colors["blue"], anchor="w").pack(fill="x", pady=(13, 4))
        _label(
            self.result_content,
            self.tool.formula,
            colors,
            9.5,
            color=colors["text"],
            fg_color=colors["card"],
            corner_radius=8,
            anchor="w",
            justify="left",
            wraplength=520,
            padx=10,
            pady=8,
            font=mono(9.5),
        ).pack(fill="x")

        if result.assumptions:
            _label(self.result_content, "ASSUMPTIONS & LIMITS", colors, 8.5, "bold", colors["warning"], anchor="w").pack(fill="x", pady=(13, 4))
            _label(
                self.result_content,
                result.assumptions,
                colors,
                9,
                color=colors["muted"],
                anchor="w",
                justify="left",
                wraplength=535,
            ).pack(fill="x")

        actions = ctk.CTkFrame(self.result_content, fg_color="transparent")
        actions.pack(fill="x", pady=(15, 0))
        _secondary_button(actions, "Copy result", self.copy_result, colors, width=105).pack(side="left")
        _secondary_button(actions, "Export PDF", self.export_pdf, colors, width=96).pack(side="left", padx=(8, 0))

    def copy_result(self):
        if self.last_result is None:
            return
        text = result_to_text(self.tool, self.last_display_inputs, self.last_result)
        self.clipboard_clear()
        self.clipboard_append(text)
        self.app.set_status(f"{self.tool.title} • result copied to clipboard", "ready")

    def export_pdf(self):
        if self.last_result is None:
            return
        export_dir = user_export_dir()
        export_dir.mkdir(parents=True, exist_ok=True)
        safe_name = "".join(char if char.isalnum() or char in " _-" else "_" for char in self.tool.title).strip()
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Export calculation result",
            initialdir=str(export_dir),
            initialfile=f"{safe_name or 'calculation'}.pdf",
            defaultextension=".pdf",
            filetypes=[("PDF document", "*.pdf")],
        )
        if not path:
            return
        try:
            export_result_pdf(path, self.tool, self.last_display_inputs, self.last_result)
        except Exception as error:
            self._show_error(f"Could not export PDF: {error}")
            return
        self.app.set_status(f"PDF saved to {path}", "ready")

    def destroy(self):
        self._destroyed = True
        if self._preview_job is not None:
            try:
                self.after_cancel(self._preview_job)
            except Exception:
                pass
            self._preview_job = None
        super().destroy()


class FavoritesPage(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app, "Favorites")
        self.scroll = _scroll(self, self.colors)
        self.scroll.pack(fill="both", expand=True)

        def actions(line):
            _secondary_button(line, "Browse categories", app.show_dashboard, self.colors, width=140).pack(side="right")

        _page_header(
            self.scroll,
            self.colors,
            "Pinned workspace",
            "Favorites",
            "Calculators you marked with the star appear here. Favorites are stored locally in SQLite.",
            actions,
        )
        keys = app.db.favorite_keys()
        tools = [tool for tool in ALL_TOOLS if tool.key in keys]
        if not tools:
            EmptyState(
                self.scroll,
                self.colors,
                "No favorites yet",
                "Open any calculator and choose Add favorite to pin it here.",
                "☆",
            ).pack(fill="x", padx=24, pady=(4, 24))
            return

        grid = ctk.CTkFrame(self.scroll, fg_color="transparent")
        grid.pack(fill="x", padx=24, pady=(0, 24))
        grid.grid_columnconfigure(0, weight=1, uniform="favorite")
        grid.grid_columnconfigure(1, weight=1, uniform="favorite")
        for index, tool in enumerate(tools):
            card = ToolCard(grid, app, tool, lambda key=tool.key: app.show_tool(key))
            card.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=(0, 7) if index % 2 == 0 else (7, 0),
                pady=7,
            )


class HistoryWindow(ctk.CTkToplevel):
    def __init__(self, master, app, row):
        colors = app.colors
        super().__init__(master)
        self.title(f"History • {row.get('title', 'Calculation')}")
        self.geometry("760x680")
        self.minsize(620, 520)
        self.configure(fg_color=colors["bg"])
        self.transient(master.winfo_toplevel())
        self.after(50, self.grab_set)

        head = ctk.CTkFrame(self, fg_color=colors["panel"], corner_radius=0)
        head.pack(fill="x")
        head_inner = ctk.CTkFrame(head, fg_color="transparent")
        head_inner.pack(fill="x", padx=22, pady=16)
        _label(head_inner, "SAVED CALCULATION", colors, 8.5, "bold", colors["accent"], anchor="w").pack(fill="x")
        _label(head_inner, row.get("title", "Calculation"), colors, 18, "bold", anchor="w").pack(fill="x", pady=(3, 0))
        _label(head_inner, row.get("created_at", ""), colors, 9.5, color=colors["muted"], anchor="w").pack(fill="x", pady=(3, 0))
        ctk.CTkButton(
            head_inner,
            text="Close",
            command=self.destroy,
            width=78,
            height=32,
            corner_radius=8,
            fg_color="transparent",
            border_width=1,
            border_color=colors["border_strong"],
            hover_color=colors["card_hover"],
            text_color=colors["text"],
            font=font(9.5, "bold"),
        ).pack(side="right", anchor="n")

        scroll = _scroll(self, colors)
        scroll.pack(fill="both", expand=True)
        body = ctk.CTkFrame(scroll, fg_color=colors["card"], corner_radius=14, border_width=1, border_color=colors["border"])
        body.pack(fill="both", expand=True, padx=20, pady=18)
        inner = ctk.CTkFrame(body, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=16)
        _label(inner, row.get("summary", ""), colors, 16, "bold", anchor="w", justify="left", wraplength=620).pack(fill="x")

        try:
            payload = json.loads(row.get("result_json", "{}"))
        except (TypeError, ValueError):
            payload = {}
        rows = payload.get("rows", [])
        steps = payload.get("steps", [])
        assumptions = payload.get("assumptions", "")
        try:
            inputs = json.loads(row.get("inputs_json", "{}"))
        except (TypeError, ValueError):
            inputs = {}

        if rows:
            _label(inner, "VALUES", colors, 8.5, "bold", colors["blue"], anchor="w").pack(fill="x", pady=(15, 5))
            for index, pair in enumerate(rows):
                if not isinstance(pair, (list, tuple)) or len(pair) < 2:
                    continue
                value_row = ctk.CTkFrame(
                    inner,
                    fg_color=colors["card_alt"] if index % 2 == 0 else colors["panel"],
                    corner_radius=7,
                )
                value_row.pack(fill="x", pady=2)
                _label(value_row, str(pair[0]), colors, 9.5, color=colors["muted"], anchor="w").pack(side="left", padx=10, pady=6)
                _label(value_row, str(pair[1]), colors, 9.5, "bold", anchor="e", justify="right", wraplength=310).pack(side="right", padx=10, pady=6)

        if inputs:
            _label(inner, "INPUTS", colors, 8.5, "bold", colors["blue"], anchor="w").pack(fill="x", pady=(15, 5))
            _label(
                inner,
                "\n".join(f"{key}: {value}" for key, value in inputs.items()),
                colors,
                9.5,
                color=colors["text"],
                justify="left",
                anchor="w",
                wraplength=620,
            ).pack(fill="x")

        if steps:
            _label(inner, "STEPS", colors, 8.5, "bold", colors["blue"], anchor="w").pack(fill="x", pady=(15, 5))
            for index, step in enumerate(steps, start=1):
                _label(inner, f"{index}.  {step}", colors, 9.5, color=colors["text"], anchor="w", justify="left", wraplength=620).pack(fill="x", pady=1)

        if assumptions:
            _label(inner, "ASSUMPTIONS & LIMITS", colors, 8.5, "bold", colors["warning"], anchor="w").pack(fill="x", pady=(15, 5))
            _label(inner, assumptions, colors, 9.5, color=colors["muted"], anchor="w", justify="left", wraplength=620).pack(fill="x")


class HistoryPage(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app, "Calculation history")
        self.scroll = _scroll(self, self.colors)
        self.scroll.pack(fill="both", expand=True)

        def actions(line):
            _secondary_button(line, "Export CSV", self.export_csv, self.colors, width=104).pack(side="right")
            _secondary_button(line, "Clear history", self.clear_history, self.colors, width=112).pack(side="right", padx=(0, 8))

        _page_header(
            self.scroll,
            self.colors,
            "Local activity",
            "Calculation history",
            "Every calculated result is stored in the local SQLite database. Review a saved result or export the complete history.",
            actions,
        )

        history = app.db.get_history(200)
        if not history:
            EmptyState(
                self.scroll,
                self.colors,
                "History is empty",
                "Run a calculation and choose Calculate. Preview calculations do not add history entries.",
                "◷",
            ).pack(fill="x", padx=24, pady=(4, 24))
            return

        _label(
            self.scroll,
            f"{len(history)} saved calculations",
            self.colors,
            9.5,
            color=self.colors["muted"],
        ).pack(fill="x", padx=25, pady=(0, 7))

        list_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        list_frame.pack(fill="x", padx=24, pady=(0, 24))
        for row in history:
            self._history_row(list_frame, row)

    def _history_row(self, parent, row):
        colors = self.colors
        card = ctk.CTkFrame(parent, corner_radius=12, fg_color=colors["card"], border_width=1, border_color=colors["border"])
        card.pack(fill="x", pady=5)
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="x", padx=14, pady=11)
        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x")
        _label(top, row.get("title", "Calculation"), colors, 12, "bold", anchor="w").pack(side="left")
        _label(top, row.get("created_at", ""), colors, 8.5, color=colors["muted"], anchor="e").pack(side="right")
        _label(
            body,
            row.get("summary", ""),
            colors,
            9.5,
            color=colors["muted"],
            anchor="w",
            justify="left",
            wraplength=780,
        ).pack(fill="x", pady=(4, 8))
        actions = ctk.CTkFrame(body, fg_color="transparent")
        actions.pack(fill="x")
        _secondary_button(actions, "View result", lambda item=row: self._view(item), colors, width=100).pack(side="left")
        _secondary_button(actions, "Copy", lambda item=row: self._copy(item), colors, width=72).pack(side="left", padx=(7, 0))

    def _view(self, row):
        HistoryWindow(self, self.app, row)

    def _copy(self, row):
        text = f"{row.get('title', '')}\n{row.get('created_at', '')}\n\n{row.get('summary', '')}"
        self.clipboard_clear()
        self.clipboard_append(text)
        self.app.set_status("History summary copied to clipboard", "ready")

    def export_csv(self):
        history = self.app.db.get_history(1000)
        if not history:
            self.app.set_status("There is no history to export.", "info")
            return
        export_dir = user_export_dir()
        export_dir.mkdir(parents=True, exist_ok=True)
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Export calculation history",
            initialdir=str(export_dir),
            initialfile="calculation_history.csv",
            defaultextension=".csv",
            filetypes=[("CSV file", "*.csv")],
        )
        if not path:
            return
        try:
            export_history_csv(path, history)
        except Exception as error:
            self.app.set_status(f"CSV export failed: {error}", "error")
            return
        self.app.set_status(f"History exported to {path}", "ready")

    def clear_history(self):
        if not messagebox.askyesno("Clear history", "Delete every saved calculation? This cannot be undone.", parent=self):
            return
        self.app.db.clear_history()
        self.app.show_history()
        self.app.set_status("Calculation history cleared", "ready")


class ReferencePage(BasePage):
    def __init__(self, master, app, topic=None):
        super().__init__(master, app, "Engineering reference")
        self.selected = topic if topic in REFERENCE_BY_KEY else "formulas"
        self.topic_var = tk.StringVar(value="")

        _page_header(
            self,
            self.colors,
            "Offline library",
            "Engineering reference",
            "Formulas, SI prefixes, symbols, component values, logic tables, and interface references. Generic guidance only — verify part-specific data in a manufacturer datasheet.",
        )
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=0, minsize=280)
        self.body.grid_columnconfigure(1, weight=1)

        left = ctk.CTkFrame(self.body, corner_radius=14, fg_color=self.colors["card"], border_width=1, border_color=self.colors["border"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_inner = ctk.CTkFrame(left, fg_color="transparent")
        left_inner.pack(fill="both", expand=True, padx=12, pady=12)
        _label(left_inner, "TOPICS", self.colors, 9, "bold", self.colors["accent"], anchor="w").pack(fill="x")
        self.topic_search = ctk.CTkEntry(
            left_inner,
            textvariable=self.topic_var,
            placeholder_text="Filter topics…",
            height=34,
            corner_radius=8,
            fg_color=self.colors["input"],
            border_color=self.colors["border"],
            text_color=self.colors["text"],
            placeholder_text_color=self.colors["muted"],
            font=font(10),
        )
        self.topic_search.pack(fill="x", pady=(8, 9))
        self.topic_search.bind("<KeyRelease>", lambda _event: self._refresh_topic_list())
        self.topic_list = _scroll(left_inner, self.colors)
        self.topic_list.pack(fill="both", expand=True)

        self.detail = _scroll(self.body, self.colors)
        self.detail.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._refresh_topic_list()
        self._render_detail()

    def _refresh_topic_list(self):
        query = self.topic_var.get().strip().lower()
        clear_children(self.topic_list)
        shown = 0
        for topic in REFERENCE_TOPICS:
            haystack = " ".join(
                [topic["title"], topic["description"], " ".join(topic.get("keywords", ()))]
            ).lower()
            if query and query not in haystack:
                continue
            shown += 1
            active = topic["key"] == self.selected
            button = ctk.CTkButton(
                self.topic_list,
                text=topic["title"],
                command=lambda key=topic["key"]: self._select(key),
                anchor="w",
                height=34,
                corner_radius=8,
                fg_color=self.colors["accent_soft"] if active else "transparent",
                hover_color=self.colors["card_hover"],
                text_color=self.colors["accent"] if active else self.colors["text"],
                font=font(9.5, "bold" if active else "normal"),
            )
            button.pack(fill="x", pady=2)
        if not shown:
            _label(self.topic_list, "No matching topics", self.colors, 9.5, color=self.colors["muted"]).pack(pady=12)

    def _select(self, key):
        self.selected = key
        self._refresh_topic_list()
        self._render_detail()
        self.app.set_status(f"Reference • {REFERENCE_BY_KEY[key]['title']}", "info")

    def _render_detail(self):
        colors = self.colors
        clear_children(self.detail)
        topic = REFERENCE_BY_KEY[self.selected]
        head = ctk.CTkFrame(self.detail, fg_color="transparent")
        head.pack(fill="x", padx=4, pady=(0, 10))
        _label(head, "REFERENCE TOPIC", colors, 8.5, "bold", colors["accent"], anchor="w").pack(fill="x")
        _label(head, topic["title"], colors, 21, "bold", anchor="w").pack(fill="x", pady=(3, 0))
        _label(
            head,
            topic["description"],
            colors,
            10,
            color=colors["muted"],
            anchor="w",
            justify="left",
            wraplength=680,
        ).pack(fill="x", pady=(4, 0))

        for section in reference_sections(self.selected):
            self._render_section(section)

        note = ctk.CTkFrame(self.detail, fg_color=colors["result_bg"], corner_radius=10, border_width=1, border_color=colors["result_border"])
        note.pack(fill="x", padx=4, pady=(14, 8))
        _label(
            note,
            "Engineering note",
            colors,
            9,
            "bold",
            colors["warning"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(9, 2))
        _label(
            note,
            "Reference tables summarize general engineering practice. Component ratings, pinouts, and register details must be checked against the exact manufacturer datasheet and the microcontroller reference manual.",
            colors,
            9,
            color=colors["muted"],
            anchor="w",
            justify="left",
            wraplength=650,
        ).pack(fill="x", padx=12, pady=(0, 9))

    def _render_section(self, section):
        colors = self.colors
        frame = ctk.CTkFrame(self.detail, fg_color=colors["card"], corner_radius=12, border_width=1, border_color=colors["border"])
        frame.pack(fill="x", padx=4, pady=5)
        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=13, pady=11)
        _label(inner, section.get("heading", "Reference"), colors, 12, "bold", colors["blue"], anchor="w").pack(fill="x", pady=(0, 7))

        if section.get("type") == "text":
            _label(
                inner,
                section.get("body", ""),
                colors,
                9.5,
                color=colors["text"],
                anchor="w",
                justify="left",
                wraplength=650,
            ).pack(fill="x")
            return

        columns = section.get("columns", [])
        rows = section.get("rows", [])
        if columns:
            table = ctk.CTkFrame(inner, fg_color="transparent")
            table.pack(fill="x")
            for index in range(len(columns)):
                table.grid_columnconfigure(index, weight=1, uniform="refcol")
            for index, column in enumerate(columns):
                _label(table, str(column), colors, 8.5, "bold", colors["muted"], anchor="w").grid(
                    row=0, column=index, sticky="nsew", padx=7, pady=5
                )
            for index, row in enumerate(rows, start=1):
                row_frame = ctk.CTkFrame(
                    table,
                    fg_color=colors["card_alt"] if index % 2 else "transparent",
                    corner_radius=6,
                )
                row_frame.grid(row=index, column=0, columnspan=len(columns), sticky="ew", pady=1)
                for col in range(len(columns)):
                    row_frame.grid_columnconfigure(col, weight=1, uniform="refcol")
                for col, value in enumerate(row):
                    if col >= len(columns):
                        break
                    _label(
                        row_frame,
                        str(value),
                        colors,
                        8.8,
                        color=colors["text"],
                        anchor="w",
                        justify="left",
                        wraplength=max(110, 610 // max(1, len(columns))),
                    ).grid(row=0, column=col, sticky="nsew", padx=7, pady=6)
        if section.get("note"):
            _label(
                inner,
                section["note"],
                colors,
                8.5,
                color=colors["muted"],
                anchor="w",
                justify="left",
                wraplength=650,
            ).pack(fill="x", pady=(6, 0))


class ComponentsPage(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app, "Component database")
        self.search_var = tk.StringVar(value="")
        self.category_var = tk.StringVar(value="All categories")
        self.current_id = None
        self._search_job = None
        self.result_rows = {}

        _page_header(
            self,
            self.colors,
            "Local SQLite library",
            "Component database",
            "Browse component families and reference notes. Manufacturer ratings, pinouts, and datasheet links are shown only when verified data is available.",
        )
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        self.body.grid_rowconfigure(0, weight=1)
        self.body.grid_columnconfigure(0, weight=0, minsize=330)
        self.body.grid_columnconfigure(1, weight=1)

        left = ctk.CTkFrame(self.body, corner_radius=14, fg_color=self.colors["card"], border_width=1, border_color=self.colors["border"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_inner = ctk.CTkFrame(left, fg_color="transparent")
        left_inner.pack(fill="both", expand=True, padx=12, pady=12)
        _label(left_inner, "SEARCH COMPONENTS", self.colors, 9, "bold", self.colors["accent"], anchor="w").pack(fill="x")
        search = ctk.CTkEntry(
            left_inner,
            textvariable=self.search_var,
            placeholder_text="Part number, name, application…",
            height=36,
            corner_radius=8,
            fg_color=self.colors["input"],
            border_color=self.colors["border"],
            text_color=self.colors["text"],
            placeholder_text_color=self.colors["muted"],
            font=font(10),
        )
        search.pack(fill="x", pady=(8, 7))
        search.bind("<KeyRelease>", lambda _event: self._schedule_refresh())

        categories = ["All categories"] + self.app.db.component_categories()
        self.category_menu = ctk.CTkOptionMenu(
            left_inner,
            values=categories,
            variable=self.category_var,
            command=lambda _value: self._refresh_results(),
            height=34,
            corner_radius=8,
            fg_color=self.colors["input"],
            button_color=self.colors["border"],
            button_hover_color=self.colors["border_strong"],
            dropdown_fg_color=self.colors["panel"],
            dropdown_hover_color=self.colors["accent_soft"],
            text_color=self.colors["text"],
            dropdown_text_color=self.colors["text"],
            font=font(9.5, "bold"),
            dropdown_font=font(9.5),
            dynamic_resizing=False,
        )
        self.category_menu.set(self.category_var.get())
        self.category_menu.pack(fill="x", pady=(0, 7))
        self.count_label = _label(left_inner, "", self.colors, 8.5, color=self.colors["muted"], anchor="w")
        self.count_label.pack(fill="x", pady=(0, 5))
        self.results = _scroll(left_inner, self.colors)
        self.results.pack(fill="both", expand=True)

        self.detail = _scroll(self.body, self.colors)
        self.detail.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self._refresh_results()

    def _schedule_refresh(self):
        if self._search_job is not None:
            try:
                self.after_cancel(self._search_job)
            except Exception:
                pass
        self._search_job = self.after(250, self._refresh_results)

    def _refresh_results(self):
        self._search_job = None
        components = self.app.db.get_components(self.category_var.get(), self.search_var.get())
        self.result_rows = {}
        clear_children(self.results)
        self.count_label.configure(text=f"{len(components)} component references")
        if not components:
            _label(self.results, "No matching components.", self.colors, 9.5, color=self.colors["muted"]).pack(pady=16)
            clear_children(self.detail)
            EmptyState(
                self.detail,
                self.colors,
                "No component selected",
                "Change the search term or category filter to find a local reference entry.",
                "▤",
            ).pack(fill="x", padx=4, pady=4)
            self.current_id = None
            return

        ids = {item["id"] for item in components}
        if self.current_id not in ids:
            self.current_id = components[0]["id"]
        for component in components:
            self._result_row(component)
        self._show_component(self.current_id)
        self.app.set_status(f"Component database • {len(components)} references shown", "info")

    def _result_row(self, component):
        colors = self.colors
        card = ctk.CTkFrame(
            self.results,
            corner_radius=9,
            fg_color=colors["accent_soft"] if component["id"] == self.current_id else colors["card_alt"],
            border_width=1,
            border_color=colors["border"],
        )
        card._theme_colors = colors
        card.pack(fill="x", pady=3)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=10, pady=8)
        _label(inner, component["name"], colors, 10.5, "bold", anchor="w", justify="left", wraplength=285).pack(fill="x")
        part = component.get("part_number") or "Part number not provided"
        _label(inner, f"{component['category']}  •  {part}", colors, 8.3, color=colors["muted"], anchor="w", justify="left", wraplength=285).pack(fill="x", pady=(3, 0))
        bind_click_tree(card, lambda cid=component["id"]: self._select_component(cid))
        self.result_rows[component["id"]] = card

    def _select_component(self, component_id):
        self.current_id = component_id
        for cid, card in self.result_rows.items():
            card.configure(fg_color=self.colors["accent_soft"] if cid == component_id else self.colors["card_alt"])
        self._show_component(component_id)

    def _show_component(self, component_id):
        colors = self.colors
        component = self.app.db.get_component(component_id)
        clear_children(self.detail)
        if not component:
            return
        inner = ctk.CTkFrame(self.detail, fg_color=colors["card"], corner_radius=14, border_width=1, border_color=colors["border"])
        inner.pack(fill="both", expand=True, padx=4, pady=4)
        body = ctk.CTkFrame(inner, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=17, pady=15)

        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x")
        _pill(top, component["category"], colors, colors["blue"], colors["blue_soft"]).pack(side="left")
        verified = bool(component.get("verified"))
        _pill(
            top,
            "VERIFIED" if verified else "UNVERIFIED REFERENCE",
            colors,
            colors["accent"] if verified else colors["warning"],
            colors["accent_soft"] if verified else colors["card_alt"],
        ).pack(side="right")
        _label(body, component["name"], colors, 21, "bold", anchor="w", justify="left", wraplength=600).pack(fill="x", pady=(10, 0))
        part = component.get("part_number") or "Part number not provided"
        _label(body, part, colors, 10, color=colors["muted"], anchor="w").pack(fill="x", pady=(3, 8))

        description = component.get("description") or "Description not provided."
        _label(body, description, colors, 10, color=colors["text"], anchor="w", justify="left", wraplength=620).pack(fill="x", pady=(0, 11))

        specs = [
            ("Maximum voltage", component.get("max_voltage")),
            ("Maximum current", component.get("max_current")),
            ("Power rating", component.get("power_rating")),
            ("Pin configuration", component.get("pin_configuration")),
            ("Typical applications", component.get("applications")),
        ]
        for index, (name, value) in enumerate(specs):
            row = ctk.CTkFrame(
                body,
                fg_color=colors["card_alt"] if index % 2 == 0 else colors["panel"],
                corner_radius=7,
            )
            row.pack(fill="x", pady=2)
            _label(row, name, colors, 9, color=colors["muted"], anchor="w").pack(side="left", padx=10, pady=7)
            _label(
                row,
                str(value) if value else "Not provided / not verified",
                colors,
                9,
                "bold" if value else "normal",
                colors["text"] if value else colors["muted"],
                anchor="e",
                justify="right",
                wraplength=360,
            ).pack(side="right", padx=10, pady=7)

        _label(body, "DATASHEET", colors, 8.5, "bold", colors["blue"], anchor="w").pack(fill="x", pady=(13, 4))
        datasheet = component.get("datasheet_url")
        if datasheet:
            _label(body, datasheet, colors, 9, color=colors["text"], anchor="w", justify="left", wraplength=600).pack(fill="x")
            ctk.CTkButton(
                body,
                text="Open datasheet",
                command=lambda url=datasheet: webbrowser.open(url),
                width=118,
                height=32,
                corner_radius=8,
                fg_color=colors["blue"],
                hover_color=colors["blue_hover"],
                text_color="#FFFFFF",
                font=font(9.5, "bold"),
            ).pack(anchor="w", pady=(7, 0))
        else:
            _label(
                body,
                "Datasheet URL not provided. No manufacturer rating or pinout is inferred for this entry.",
                colors,
                9,
                color=colors["muted"],
                anchor="w",
                justify="left",
                wraplength=600,
            ).pack(fill="x")

        note = ctk.CTkFrame(body, fg_color=colors["result_bg"], corner_radius=9, border_width=1, border_color=colors["result_border"])
        note.pack(fill="x", pady=(14, 0))
        _label(
            note,
            "VERIFICATION NOTE",
            colors,
            8.5,
            "bold",
            colors["warning"],
            anchor="w",
        ).pack(fill="x", padx=11, pady=(8, 2))
        _label(
            note,
            component.get("notes") or "This reference entry has not been verified against a manufacturer datasheet.",
            colors,
            9,
            color=colors["muted"],
            anchor="w",
            justify="left",
            wraplength=590,
        ).pack(fill="x", padx=11, pady=(0, 8))
        self.app.set_status(f"Component reference • {component['name']} • unverified data", "info")
