"""Reusable cards, badges, and Matplotlib panels for the toolkit UI."""

from __future__ import annotations

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from toolkit.catalog import RESISTOR_COLOR_HEX
from toolkit.ui.theme import font, mono, visual_palette
from toolkit.visuals import render_visual


def clear_children(widget):
    for child in widget.winfo_children():
        child.destroy()


def bind_click_tree(widget, command):
    """Make a card and all of its labels clickable."""
    def clicked(_event=None):
        command()

    def enter(_event=None):
        _hover_card(widget, True)

    def leave(_event=None):
        _hover_card(widget, False)

    def apply(item):
        item.bind("<Button-1>", clicked)
        item.bind("<Enter>", enter)
        item.bind("<Leave>", leave)
        for child in item.winfo_children():
            apply(child)

    apply(widget)


def _hover_card(widget, active):
    colors = getattr(widget, "_theme_colors", None)
    if not colors or not isinstance(widget, ctk.CTkFrame):
        return
    widget.configure(fg_color=colors["card_hover"] if active else colors["card"])


class IconBadge(ctk.CTkFrame):
    def __init__(self, master, colors, text, size=42, accent="accent"):
        super().__init__(
            master,
            width=size,
            height=size,
            corner_radius=max(8, size // 4),
            fg_color=colors["accent_soft"] if accent == "accent" else colors["blue_soft"],
        )
        self.grid_propagate(False)
        self.pack_propagate(False)
        ctk.CTkLabel(
            self,
            text=text,
            font=font(max(10, size // 3), "bold"),
            text_color=colors["accent"] if accent == "accent" else colors["blue"],
        ).pack(expand=True)


class ToolCard(ctk.CTkFrame):
    """Clickable calculator card used on dashboards, search, and categories."""

    def __init__(self, master, app, tool, command, compact=False):
        colors = app.colors
        super().__init__(
            master,
            corner_radius=14,
            fg_color=colors["card"],
            border_width=1,
            border_color=colors["border"],
        )
        self._theme_colors = colors
        self.tool = tool

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=14)

        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x")
        IconBadge(top, colors, tool.icon, size=38).pack(side="left", padx=(0, 11))
        title_box = ctk.CTkFrame(top, fg_color="transparent")
        title_box.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            title_box,
            text=tool.title,
            font=font(14 if not compact else 13, "bold"),
            text_color=colors["text"],
            anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            title_box,
            text=tool.category.replace("_", " ").title(),
            font=font(9, "bold"),
            text_color=colors["accent"],
            anchor="w",
        ).pack(fill="x")
        if app.db.is_favorite(tool.key):
            ctk.CTkLabel(top, text="★", font=font(15, "bold"), text_color=colors["warning"]).pack(side="right")

        ctk.CTkLabel(
            body,
            text=tool.description,
            font=font(10.5),
            text_color=colors["muted"],
            justify="left",
            anchor="w",
            wraplength=360 if not compact else 300,
        ).pack(fill="x", pady=(11, 7))

        footer = ctk.CTkFrame(body, fg_color="transparent")
        footer.pack(fill="x", pady=(1, 0))
        mode = "Reference" if tool.kind == "reference" else "Calculator"
        ctk.CTkLabel(
            footer,
            text=mode,
            font=font(9, "bold"),
            text_color=colors["blue"],
            fg_color=colors["blue_soft"],
            corner_radius=6,
            padx=8,
            pady=3,
        ).pack(side="left")
        if tool.visual and tool.kind != "reference":
            ctk.CTkLabel(
                footer,
                text="Live diagram",
                font=font(9),
                text_color=colors["muted"],
            ).pack(side="right")

        bind_click_tree(self, command)


class MetricCard(ctk.CTkFrame):
    def __init__(self, master, colors, value, label, accent=None):
        super().__init__(master, corner_radius=12, fg_color=colors["card_alt"])
        accent = accent or colors["accent"]
        ctk.CTkLabel(
            self,
            text=str(value),
            font=font(22, "bold"),
            text_color=accent,
            anchor="w",
        ).pack(fill="x", padx=14, pady=(11, 0))
        ctk.CTkLabel(
            self,
            text=label,
            font=font(9.5, "bold"),
            text_color=colors["muted"],
            anchor="w",
        ).pack(fill="x", padx=14, pady=(1, 11))


class EmptyState(ctk.CTkFrame):
    def __init__(self, master, colors, title, message, icon="∅"):
        super().__init__(master, corner_radius=14, fg_color=colors["card"], border_width=1, border_color=colors["border"])
        ctk.CTkLabel(self, text=icon, font=font(30, "bold"), text_color=colors["muted"]).pack(pady=(28, 4))
        ctk.CTkLabel(self, text=title, font=font(15, "bold"), text_color=colors["text"]).pack()
        ctk.CTkLabel(
            self,
            text=message,
            font=font(10.5),
            text_color=colors["muted"],
            wraplength=420,
            justify="center",
        ).pack(pady=(5, 28), padx=20)


class VisualPanel(ctk.CTkFrame):
    """Embedded Matplotlib figure that redraws with each calculation."""

    def __init__(self, master, app, visual_key, title="Live diagram"):
        colors = app.colors
        super().__init__(master, corner_radius=14, fg_color=colors["card"], border_width=1, border_color=colors["border"])
        self.app = app
        self.visual_key = visual_key

        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=14, pady=(12, 4))
        ctk.CTkLabel(
            head,
            text=title,
            font=font(10, "bold"),
            text_color=colors["text"],
            anchor="w",
        ).pack(side="left")
        ctk.CTkLabel(
            head,
            text="Calculated values update the drawing",
            font=font(8.5),
            text_color=colors["muted"],
        ).pack(side="right")

        self.figure = Figure(figsize=(4.3, 3.15), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        widget = self.canvas.get_tk_widget()
        widget.configure(bg=colors["panel"], highlightthickness=0, height=300)
        widget.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.render({})

    def render(self, values=None):
        try:
            render_visual(self.figure, self.visual_key, visual_palette(self.app.colors), values or {})
            self.canvas.draw_idle()
        except Exception:
            # A diagram must never stop a valid calculation from being shown.
            self.figure.clear()
            self.figure.set_facecolor(self.app.colors["panel"])
            ax = self.figure.add_subplot(111)
            ax.set_facecolor(self.app.colors["panel"])
            ax.set_xticks([])
            ax.set_yticks([])
            ax.text(
                0.5,
                0.5,
                "Diagram could not be rendered.",
                ha="center",
                va="center",
                color=self.app.colors["muted"],
                transform=ax.transAxes,
            )
            self.canvas.draw_idle()

    def destroy(self):
        try:
            plt.close(self.figure)
        except Exception:
            pass
        super().destroy()


class ColorSwatch(ctk.CTkFrame):
    def __init__(self, master, color_name, size=26):
        color = RESISTOR_COLOR_HEX.get(color_name, "#7C8798")
        super().__init__(master, width=size, height=size, corner_radius=6, fg_color=color, border_width=1, border_color="#475569")
        self.grid_propagate(False)

    def set_color(self, color_name):
        self.configure(fg_color=RESISTOR_COLOR_HEX.get(color_name, "#7C8798"))


__all__ = [
    "ColorSwatch",
    "EmptyState",
    "IconBadge",
    "MetricCard",
    "ToolCard",
    "VisualPanel",
    "bind_click_tree",
    "clear_children",
]
