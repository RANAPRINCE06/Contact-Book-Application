"""
Main Application class: orchestrates all views, sidebar, and theme.
"""
import customtkinter as ctk

from manager import ContactManager
from theme import DARK, LIGHT, FONTS
from sidebar import Sidebar
from views import DashboardView, ContactsView, FavoritesView, SettingsView
from modal import ContactModal


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self._dark   = True
        self._theme  = dict(DARK)
        self._manager = ContactManager()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("ContactBook")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(fg_color=self._theme["bg"])

        self._current_view_name = "Dashboard"
        self._views = {}

        self._build_layout()
        self._show_view("Dashboard")

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build_layout(self):
        t = self._theme

        # Root: sidebar | content
        self._sidebar = Sidebar(self, t, self._navigate)
        self._sidebar.set_add_command(self._open_add_modal)
        self._sidebar.pack(side="left", fill="y")

        self._content = ctk.CTkFrame(self, fg_color=t["bg"], corner_radius=0)
        self._content.pack(side="left", fill="both", expand=True)

        # Pre-build all views (hidden until needed)
        self._views["Dashboard"] = DashboardView(
            self._content, t, self._manager, on_add=self._open_add_modal)
        self._views["Contacts"] = ContactsView(
            self._content, t, self._manager,
            on_edit=self._open_edit_modal,
            on_add=self._open_add_modal)
        self._views["Favorites"] = FavoritesView(
            self._content, t, self._manager,
            on_edit=self._open_edit_modal)
        self._views["Settings"] = SettingsView(
            self._content, t, self._manager,
            on_theme_toggle=self._apply_theme)

    # ── Navigation ────────────────────────────────────────────────────────────

    def _navigate(self, name: str):
        if name == self._current_view_name:
            return
        self._show_view(name)

    def _show_view(self, name: str):
        # Hide current
        if self._current_view_name in self._views:
            self._views[self._current_view_name].pack_forget()

        self._current_view_name = name
        self._sidebar.set_active(name)

        view = self._views[name]
        view.refresh()
        view.pack(fill="both", expand=True)
        view.fade_in()

    # ── Modals ────────────────────────────────────────────────────────────────

    def _open_add_modal(self):
        ContactModal(self, self._theme,
                     contact=None,
                     on_save=self._on_contact_save)

    def _open_edit_modal(self, contact):
        ContactModal(self, self._theme,
                     contact=contact,
                     on_save=self._on_contact_save)

    def _on_contact_save(self, contact, is_edit: bool):
        if is_edit:
            self._manager.update(contact)
        else:
            self._manager.add(contact)

    # ── Theme ─────────────────────────────────────────────────────────────────

    def _apply_theme(self, dark: bool):
        self._dark  = dark
        self._theme = dict(DARK if dark else LIGHT)
        ctk.set_appearance_mode("dark" if dark else "light")

        self.configure(fg_color=self._theme["bg"])
        self._content.configure(fg_color=self._theme["bg"])

        # Rebuild sidebar with new theme
        self._sidebar.destroy()
        self._sidebar = Sidebar(self, self._theme, self._navigate)
        self._sidebar.set_add_command(self._open_add_modal)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.set_active(self._current_view_name)

        # Rebuild views
        current = self._current_view_name
        for v in self._views.values():
            v.destroy()
        self._views = {}

        t = self._theme
        self._views["Dashboard"] = DashboardView(
            self._content, t, self._manager, on_add=self._open_add_modal)
        self._views["Contacts"]  = ContactsView(
            self._content, t, self._manager,
            on_edit=self._open_edit_modal, on_add=self._open_add_modal)
        self._views["Favorites"] = FavoritesView(
            self._content, t, self._manager, on_edit=self._open_edit_modal)
        self._views["Settings"]  = SettingsView(
            self._content, t, self._manager, on_theme_toggle=self._apply_theme)
        self._views["Settings"].set_dark_mode(dark)

        self._current_view_name = None
        self._show_view(current)
