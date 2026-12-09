"""Shared colors and typography for the Engineering Toolkit UI."""

FONT_FAMILY = "Segoe UI"
MONO_FAMILY = "Consolas"
DISPLAY_FAMILY = "Segoe UI Semibold"


THEMES = {
    "dark": {
        "name": "dark",
        "bg": "#12151C",
        "sidebar": "#0D1118",
        "panel": "#1C222D",
        "card": "#1C222D",
        "card_hover": "#252E3B",
        "card_alt": "#232B38",
        "input": "#111720",
        "border": "#2A3342",
        "border_strong": "#3A4658",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "accent": "#00C8A0",
        "accent_hover": "#00A987",
        "accent_soft": "#153D35",
        "blue": "#3B82F6",
        "blue_hover": "#2563EB",
        "blue_soft": "#172B4D",
        "red": "#F87171",
        "red_bg": "#3A1D26",
        "warning": "#FBBF24",
        "success": "#34D399",
        "result_bg": "#14231F",
        "result_border": "#1F4B41",
        "nav_active": "#173B35",
        "nav_active_text": "#F1F5F9",
        "scroll": "#2A3342",
        "scroll_hover": "#3A4658",
    },
    "light": {
        "name": "light",
        "bg": "#F3F6FB",
        "sidebar": "#E9EFF7",
        "panel": "#FFFFFF",
        "card": "#FFFFFF",
        "card_hover": "#F5F9FF",
        "card_alt": "#F8FAFC",
        "input": "#F8FAFC",
        "border": "#D7E0EA",
        "border_strong": "#B9C6D6",
        "text": "#0F172A",
        "muted": "#64748B",
        "accent": "#008F76",
        "accent_hover": "#007A65",
        "accent_soft": "#DFF7F0",
        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "blue_soft": "#E6EEFF",
        "red": "#DC2626",
        "red_bg": "#FEE2E2",
        "warning": "#B45309",
        "success": "#047857",
        "result_bg": "#E9FBF6",
        "result_border": "#A7E8D8",
        "nav_active": "#D6F5ED",
        "nav_active_text": "#0F172A",
        "scroll": "#CBD5E1",
        "scroll_hover": "#94A3B8",
    },
}


def get_theme(name):
    """Return a palette, falling back to the dark engineering theme."""
    return THEMES.get(str(name).lower(), THEMES["dark"])


def font(size=12, weight="normal", family=FONT_FAMILY):
    """Build a Tkinter font tuple without creating global font objects."""
    return (family, size, weight)


def mono(size=12, weight="normal"):
    return (MONO_FAMILY, size, weight)


def display(size=24, weight="bold"):
    return (DISPLAY_FAMILY, size, weight)


def visual_palette(colors):
    """Map the UI palette to the keys used by toolkit.visuals."""
    return {
        "bg": colors["bg"],
        "panel": colors["panel"],
        "card": colors["card_alt"],
        "border": colors["border"],
        "text": colors["text"],
        "muted": colors["muted"],
        "accent": colors["accent"],
        "blue": colors["blue"],
        "red": colors["red"],
    }
