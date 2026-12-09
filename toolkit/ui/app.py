"""Main CustomTkinter application shell for the Engineering Toolkit."""

from __future__ import annotations

import logging
import os
import sys
import tkinter as tk

import customtkinter as ctk

from database.db_manager import DatabaseManager
from toolkit.error_reporting import log_exception, show_error_dialog
from toolkit.paths import APP_NAME, APP_VERSION, app_icon_path
from toolkit.runtime import configure_tcl_environment
from toolkit.catalog import ALL_TOOLS, CATEGORY_INFO, CATEGORY_ORDER, TOOL_BY_KEY, category_title
from toolkit.ui.pages import (
    CategoryPage,
    ComponentsPage,
    DashboardPage,
    FavoritesPage,
    HistoryPage,
    ReferencePage,
    ToolPage,
)
from toolkit.ui.theme import font, get_theme
from toolkit.ui.widgets import IconBadge


LOGGER = logging.getLogger(__name__)


class EngineeringToolkit(ctk.CTk):
    def __init__(self, db_path=None):
        super().__init__()
        self.db = DatabaseManager(db_path) if db_path else DatabaseManager()
        theme_name = self.db.get_preference("theme", "dark")
        self.colors = get_theme(theme_name)
        ctk.set_appearance_mode(self.colors["name"])
        ctk.set_default_color_theme("dark-blue" if self.colors["name"] == "dark" else "blue")

        self.search_var = tk.StringVar(value="")
        self._search_job = None
        self._suspend_search = False
        self._current_page = None
        self._current_route = None
        self._tool_pages = {}
        self.nav_buttons = {}

        self.title(f"{APP_NAME} — Engineering Toolkit")
        self._apply_window_icon()
        self.geometry("1240x820")
        self.minsize(1060, 700)
        self.configure(fg_color=self.colors["bg"])
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self._center_window()
        self._build_shell()
        self.search_var.trace_add("write", self._search_changed)
        self.show_dashboard()
        LOGGER.info(
            "Application started: version=%s frozen=%s database=%s cwd=%s",
            APP_VERSION,
            getattr(sys, "frozen", False),
            self.db.path,
            os.getcwd(),
        )

    def _apply_window_icon(self):
        icon = app_icon_path()
        if not icon.is_file():
            LOGGER.warning("Application icon is missing: %s", icon)
            return
        try:
            self.iconbitmap(default=str(icon))
        except tk.TclError:
            LOGGER.exception("Could not set the application window icon")

    def report_callback_exception(self, exc_type, exc_value, exc_traceback):
        """Log unexpected Tk callback failures and show them to the user."""
        if exc_type is tk.TclError and "invalid command name" in str(exc_value):
            LOGGER.debug("Ignoring Tk callback for a widget that was already closed")
            return
        log_exception(exc_type, exc_value, exc_traceback, "Unhandled Tk callback exception")
        show_error_dialog(
            f"{APP_NAME} - Unexpected Error",
            f"An unexpected error occurred:\n{exc_value}",
        )

    def _center_window(self):
        self.update_idletasks()
        width = min(1240, max(1060, self.winfo_screenwidth() - 180))
        height = min(820, max(700, self.winfo_screenheight() - 140))
        x = max(0, (self.winfo_screenwidth() - width) // 2)
        y = max(0, (self.winfo_screenheight() - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_shell(self):
        colors = self.colors
        for index in range(2):
            self.grid_columnconfigure(index, weight=1 if index == 1 else 0)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.sidebar = ctk.CTkFrame(self, width=244, corner_radius=0, fg_color=colors["sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(2, weight=1)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self._build_sidebar()

        self.main = ctk.CTkFrame(self, corner_radius=0, fg_color=colors["bg"])
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.grid_rowconfigure(1, weight=1)
        self.main.grid_columnconfigure(0, weight=1)
        self._build_topbar()

        self.page_container = ctk.CTkFrame(self.main, corner_radius=0, fg_color=colors["bg"])
        self.page_container.grid(row=1, column=0, sticky="nsew")
        self.page_container.grid_rowconfigure(0, weight=1)
        self.page_container.grid_columnconfigure(0, weight=1)

        self._build_statusbar()

    def _build_sidebar(self):
        colors = self.colors
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="ew", padx=16, pady=(18, 12))
        IconBadge(brand, colors, "EC", size=42).pack(side="left", padx=(0, 10))
        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(
            brand_text,
            text=APP_NAME,
            font=font(13, "bold"),
            text_color=colors["text"],
            anchor="w",
            justify="left",
            wraplength=156,
        ).pack(fill="x")
        ctk.CTkLabel(
            brand_text,
            text="ENGINEERING TOOLKIT",
            font=font(7.5, "bold"),
            text_color=colors["accent"],
            anchor="w",
        ).pack(fill="x", pady=(3, 0))

        search_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        search_box.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))
        ctk.CTkLabel(search_box, text="SEARCH TOOLS", font=font(7.5, "bold"), text_color=colors["muted"], anchor="w").pack(fill="x", padx=2, pady=(0, 4))
        self.sidebar_search = ctk.CTkEntry(
            search_box,
            textvariable=self.search_var,
            placeholder_text="Search tools…",
            height=36,
            corner_radius=9,
            fg_color=colors["input"],
            border_color=colors["border"],
            text_color=colors["text"],
            placeholder_text_color=colors["muted"],
            font=font(10),
        )
        self.sidebar_search.pack(fill="x")

        nav_scroll = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            scrollbar_fg_color=colors["sidebar"],
            scrollbar_button_color=colors["scroll"],
            scrollbar_button_hover_color=colors["scroll_hover"],
        )
        nav_scroll.grid(row=2, column=0, sticky="nsew", padx=(9, 5), pady=(2, 5))

        self._nav_section(nav_scroll, "WORKSPACE")
        self._nav_button(nav_scroll, "dashboard", "◫", "Dashboard", lambda: self.show_dashboard())
        self._nav_button(nav_scroll, "favorites", "★", "Favorites", self.show_favorites)
        self._nav_button(nav_scroll, "history", "◷", "History", self.show_history)
        self._nav_button(nav_scroll, "components", "▤", "Components", self.show_components)
        self._nav_button(nav_scroll, "reference", "◇", "Reference", lambda: self.show_reference())
        self._nav_section(nav_scroll, "CATEGORIES")
        for category in CATEGORY_ORDER:
            info = CATEGORY_INFO[category]
            self._nav_button(
                nav_scroll,
                category,
                info["icon"],
                info["title"],
                lambda cat=category: self.show_category(cat),
            )
        self._nav_section(nav_scroll, f"{len(ALL_TOOLS)} TOOLS + {self.db.component_count()} COMPONENTS")

        footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer.grid(row=3, column=0, sticky="ew", padx=14, pady=(4, 14))
        ctk.CTkButton(
            footer,
            text="☀  Light theme" if colors["name"] == "dark" else "☾  Dark theme",
            command=self.toggle_theme,
            height=34,
            corner_radius=8,
            fg_color=colors["card"],
            hover_color=colors["card_hover"],
            border_width=1,
            border_color=colors["border"],
            text_color=colors["text"],
            font=font(9.5, "bold"),
        ).pack(fill="x")
        ctk.CTkLabel(
            footer,
            text=f"Version {APP_VERSION}  •  Offline calculations",
            font=font(7.5),
            text_color=colors["muted"],
        ).pack(pady=(7, 0))

    def _nav_section(self, parent, title):
        ctk.CTkLabel(
            parent,
            text=title,
            font=font(7.5, "bold"),
            text_color=self.colors["muted"],
            anchor="w",
        ).pack(fill="x", padx=8, pady=(13, 5))

    def _nav_button(self, parent, key, icon, label, command):
        colors = self.colors
        button = ctk.CTkButton(
            parent,
            text=f"{icon}   {label}",
            command=lambda: self._run_navigation(command),
            height=33,
            corner_radius=8,
            anchor="w",
            fg_color="transparent",
            hover_color=colors["card_hover"],
            text_color=colors["text"],
            font=font(9.7, "normal"),
        )
        button.pack(fill="x", padx=4, pady=1)
        self.nav_buttons[key] = button

    def _run_navigation(self, command):
        self._clear_search()
        command()

    def _build_topbar(self):
        colors = self.colors
        top = ctk.CTkFrame(self.main, height=58, corner_radius=0, fg_color=colors["bg"])
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)
        inner = ctk.CTkFrame(top, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=22, pady=10)
        self.page_title_label = ctk.CTkLabel(
            inner,
            text="Dashboard",
            font=font(13, "bold"),
            text_color=colors["text"],
            anchor="w",
        )
        self.page_title_label.pack(side="left")
        ctk.CTkLabel(
            inner,
            text="LOCAL SQLITE  •  OFFLINE READY",
            font=font(8, "bold"),
            text_color=colors["accent"],
            fg_color=colors["accent_soft"],
            corner_radius=6,
            padx=9,
            pady=4,
        ).pack(side="right")

    def _build_statusbar(self):
        colors = self.colors
        bar = ctk.CTkFrame(self, height=28, corner_radius=0, fg_color=colors["sidebar"])
        bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        bar.grid_propagate(False)
        self.status_dot = ctk.CTkLabel(bar, text="●", font=font(9), text_color=colors["accent"])
        self.status_dot.pack(side="left", padx=(15, 5), pady=4)
        self.status_message = ctk.CTkLabel(
            bar,
            text="Ready",
            font=font(8.5),
            text_color=colors["muted"],
            anchor="w",
        )
        self.status_message.pack(side="left", fill="x", expand=True, pady=4)
        ctk.CTkLabel(
            bar,
            text=f"{len(ALL_TOOLS)} tools  •  Local data  •  No cloud connection",
            font=font(8),
            text_color=colors["muted"],
            anchor="e",
        ).pack(side="right", padx=15, pady=4)

    def set_status(self, message, kind="info"):
        if not hasattr(self, "status_message"):
            return
        color = {
            "ready": self.colors["accent"],
            "info": self.colors["blue"],
            "error": self.colors["red"],
        }.get(kind, self.colors["muted"])
        self.status_dot.configure(text_color=color)
        self.status_message.configure(text=message)

    def set_page_title(self, title):
        if hasattr(self, "page_title_label"):
            self.page_title_label.configure(text=title)

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def _search_changed(self, *_args):
        if self._suspend_search:
            return
        if self._search_job is not None:
            try:
                self.after_cancel(self._search_job)
            except Exception:
                pass
        self._search_job = self.after(350, self._apply_search)

    def _apply_search(self):
        self._search_job = None
        query = self.search_var.get().strip()
        if not query:
            if self._current_route and self._current_route[0] == "dashboard" and isinstance(self._current_page, DashboardPage):
                self._current_page.set_search("")
            return
        if self._current_route and self._current_route[0] == "dashboard" and isinstance(self._current_page, DashboardPage):
            self._current_page.set_search(query)
            self._set_active("dashboard")
            return
        self.show_dashboard(query=query)

    def _set_search_text(self, text):
        if self.search_var.get() == text:
            return
        self._suspend_search = True
        try:
            self.search_var.set(text)
        finally:
            self._suspend_search = False

    def _clear_search(self):
        self._set_search_text("")

    # ------------------------------------------------------------------
    # Page routing
    # ------------------------------------------------------------------

    def _hide_current(self):
        page = self._current_page
        if page is None:
            return
        try:
            if self._current_route and self._current_route[0] == "tool":
                page.grid_remove()
            else:
                page.destroy()
        except Exception:
            pass
        self._current_page = None

    def _activate(self, page, route, title, nav_key):
        page.grid(row=0, column=0, sticky="nsew")
        page.tkraise()
        self._current_page = page
        self._current_route = route
        self.set_page_title(title)
        self._set_active(nav_key)

    def _set_active(self, active_key):
        colors = self.colors
        for key, button in self.nav_buttons.items():
            active = key == active_key
            button.configure(
                fg_color=colors["nav_active"] if active else "transparent",
                text_color=colors["nav_active_text"] if active else colors["text"],
                font=font(9.7, "bold" if active else "normal"),
            )

    def show_dashboard(self, query=""):
        query = (query or "").strip()
        self._set_search_text(query)
        self._hide_current()
        page = DashboardPage(self.page_container, self, query)
        route = ("dashboard",)
        title = "Search results" if query else "Dashboard"
        self._activate(page, route, title, "dashboard")
        self.set_status(
            f"Dashboard ready • {len(ALL_TOOLS)} tools available offline",
            "ready",
        )

    def show_category(self, category):
        if category not in CATEGORY_INFO:
            self.set_status("Unknown calculator category", "error")
            return
        self._clear_search()
        self._hide_current()
        page = CategoryPage(self.page_container, self, category)
        self._activate(page, ("category", category), category_title(category), category)
        self.set_status(f"{category_title(category)} • {len(CATEGORY_INFO)} categories available", "info")

    def show_tool(self, tool_key):
        tool = TOOL_BY_KEY.get(tool_key)
        if tool is None:
            self.set_status(f"Calculator not found: {tool_key}", "error")
            return
        if tool.kind == "reference":
            self.show_reference(tool.reference_key)
            return
        self._clear_search()
        if tool_key in self._tool_pages:
            page = self._tool_pages[tool_key]
            if page.winfo_exists():
                self._hide_current()
                self._activate(page, ("tool", tool_key), tool.title, tool.category)
                self.set_status(f"{tool.title} • ready", "info")
                return
            self._tool_pages.pop(tool_key, None)
        self._hide_current()
        page = ToolPage(self.page_container, self, tool)
        self._tool_pages[tool_key] = page
        self._activate(page, ("tool", tool_key), tool.title, tool.category)
        self.set_status(f"{tool.title} • enter inputs or use the live preview", "info")

    def show_favorites(self):
        self._clear_search()
        self._hide_current()
        page = FavoritesPage(self.page_container, self)
        self._activate(page, ("favorites",), "Favorites", "favorites")
        self.set_status(f"Favorites • {len(self.db.favorite_keys())} pinned tools", "info")

    def show_history(self):
        self._clear_search()
        self._hide_current()
        page = HistoryPage(self.page_container, self)
        self._activate(page, ("history",), "Calculation history", "history")
        self.set_status(f"Calculation history • {self.db.history_count()} saved results", "info")

    def show_components(self):
        self._clear_search()
        self._hide_current()
        page = ComponentsPage(self.page_container, self)
        self._activate(page, ("components",), "Component database", "components")
        self.set_status(f"Component database • {self.db.component_count()} local references", "info")

    def show_reference(self, topic="formulas"):
        self._clear_search()
        self._hide_current()
        page = ReferencePage(self.page_container, self, topic)
        self._activate(page, ("reference", topic), "Engineering reference", "reference")
        self.set_status("Engineering reference • offline formulas and tables", "info")

    # ------------------------------------------------------------------
    # Theme
    # ------------------------------------------------------------------

    def toggle_theme(self):
        route = self._current_route
        query = self.search_var.get()
        new_theme = "light" if self.colors["name"] == "dark" else "dark"
        self.db.set_preference("theme", new_theme)
        self.colors = get_theme(new_theme)
        ctk.set_appearance_mode(new_theme)
        self.configure(fg_color=self.colors["bg"])
        self._rebuild_ui(route, query)

    def _rebuild_ui(self, route, query):
        if self._search_job is not None:
            try:
                self.after_cancel(self._search_job)
            except Exception:
                pass
            self._search_job = None
        for child in list(self.winfo_children()):
            child.destroy()
        self.nav_buttons = {}
        self._tool_pages = {}
        self._current_page = None
        self._current_route = None
        self._build_shell()
        if not route or route[0] == "dashboard":
            self.show_dashboard(query=query if query else "")
        elif route[0] == "category":
            self.show_category(route[1])
        elif route[0] == "tool":
            self.show_tool(route[1])
        elif route[0] == "favorites":
            self.show_favorites()
        elif route[0] == "history":
            self.show_history()
        elif route[0] == "components":
            self.show_components()
        elif route[0] == "reference":
            self.show_reference(route[1])
        else:
            self.show_dashboard()
        self.set_status(f"{self.colors['name'].title()} theme applied", "ready")

    def destroy(self):
        if self._search_job is not None:
            try:
                self.after_cancel(self._search_job)
            except Exception:
                pass
            self._search_job = None
        super().destroy()


def run():
    """Launch the desktop application after configuring bundled Tcl/Tk."""
    configure_tcl_environment()
    app = EngineeringToolkit()
    app.mainloop()
