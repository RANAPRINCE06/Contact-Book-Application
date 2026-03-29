"""
Page views for each sidebar section.
"""
import os
import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog, messagebox

from contact import CATEGORIES
from theme import FONTS
from widgets import SearchBar, AvatarCanvas
from card import ContactCard


# ─── Base View ────────────────────────────────────────────────────────────────

class BaseView(ctk.CTkFrame):
    def __init__(self, master, theme, manager, **kwargs):
        super().__init__(master, fg_color=theme["bg"], corner_radius=0, **kwargs)
        self._theme   = theme
        self._manager = manager

    def refresh(self):
        pass

    def fade_in(self):
        self._alpha_step(0, 10)

    def _alpha_step(self, step, total):
        if step < total:
            self.after(15, lambda: self._alpha_step(step + 1, total))


# ─── Dashboard ────────────────────────────────────────────────────────────────

class DashboardView(BaseView):
    def __init__(self, master, theme, manager, on_add=None, **kwargs):
        super().__init__(master, theme, manager, **kwargs)
        self._on_add = on_add
        self._build()

    def _build(self):
        t = self._theme
        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(hdr, text="Dashboard",
                     font=FONTS["title"],
                     text_color=t["text"],
                     fg_color="transparent").pack(side="left")
        ctk.CTkLabel(hdr, text="Overview of your contacts",
                     font=FONTS["small"],
                     text_color=t["text_muted"],
                     fg_color="transparent").pack(side="left", padx=16, pady=4)

        # Stats row
        self._stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._stats_frame.pack(fill="x", padx=32, pady=8)

        # Recent contacts
        self._recent_label = ctk.CTkLabel(self, text="Recent Contacts",
                                           font=FONTS["heading"],
                                           text_color=t["text_sub"],
                                           fg_color="transparent",
                                           anchor="w")
        self._recent_label.pack(fill="x", padx=32, pady=(20, 8))

        self._recent_frame = ctk.CTkScrollableFrame(self,
                                                     fg_color="transparent",
                                                     scrollbar_button_color=t["border"])
        self._recent_frame.pack(fill="both", expand=True, padx=28, pady=(0, 16))

        self.refresh()

    def refresh(self):
        t  = self._theme
        st = self._manager.stats()

        # Clear stats
        for w in self._stats_frame.winfo_children():
            w.destroy()

        cards_data = [
            ("Total",     str(st["total"]),      t["accent"],  "👥"),
            ("Favorites", str(st["favorites"]),  t["star_on"], "★"),
            ("Work",      str(st["categories"].get("Work",0)),   "#00D4FF", "💼"),
            ("Family",    str(st["categories"].get("Family",0)), "#FF6B9D", "🏠"),
        ]

        for label, val, color, icon in cards_data:
            card = ctk.CTkFrame(self._stats_frame,
                                fg_color=t["card"],
                                corner_radius=14,
                                border_width=1,
                                border_color=t["border"])
            card.pack(side="left", fill="both", expand=True, padx=6)

            ctk.CTkLabel(card, text=icon,
                         font=("Helvetica Neue", 22),
                         fg_color="transparent",
                         text_color=color).pack(pady=(16, 2))
            ctk.CTkLabel(card, text=val,
                         font=("Helvetica Neue", 28, "bold"),
                         fg_color="transparent",
                         text_color=color).pack()
            ctk.CTkLabel(card, text=label,
                         font=FONTS["small"],
                         fg_color="transparent",
                         text_color=t["text_muted"]).pack(pady=(0, 16))

        # Recent 4 contacts
        for w in self._recent_frame.winfo_children():
            w.destroy()

        contacts = self._manager.all()[:4]
        row = ctk.CTkFrame(self._recent_frame, fg_color="transparent")
        row.pack(fill="x")
        for i, c in enumerate(contacts):
            mini = ctk.CTkFrame(row, fg_color=t["card"],
                                corner_radius=12,
                                border_width=1,
                                border_color=t["border"])
            mini.pack(side="left", fill="both", expand=True, padx=6, pady=4)

            AvatarCanvas(mini, size=44, bg_color=c.avatar_color,
                         initials=c.initials, theme=t).pack(pady=(14, 4))
            ctk.CTkLabel(mini, text=c.name,
                         font=FONTS["small"],
                         text_color=t["text"],
                         fg_color="transparent",
                         wraplength=100).pack()
            ctk.CTkLabel(mini, text=c.category,
                         font=FONTS["tiny"],
                         text_color=t["text_muted"],
                         fg_color="transparent").pack(pady=(0, 12))


# ─── Contacts ─────────────────────────────────────────────────────────────────

class ContactsView(BaseView):
    def __init__(self, master, theme, manager, on_edit=None, on_add=None, **kwargs):
        super().__init__(master, theme, manager, **kwargs)
        self._on_edit = on_edit
        self._on_add  = on_add
        self._query   = ""
        self._build()
        self._manager.subscribe(self.refresh)

    def _build(self):
        t = self._theme

        # Top bar
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=(24, 8))

        ctk.CTkLabel(top, text="All Contacts",
                     font=FONTS["title"],
                     text_color=t["text"],
                     fg_color="transparent").pack(side="left")

        add_btn = ctk.CTkButton(top, text="＋  Add Contact",
                                 font=("Helvetica Neue", 13, "bold"),
                                 fg_color=t["accent"],
                                 text_color="#000000",
                                 hover_color=t["accent2"],
                                 corner_radius=10,
                                 height=38,
                                 command=self._on_add)
        add_btn.pack(side="right")

        # Search bar
        self._search = SearchBar(self, t, self._on_search)
        self._search.pack(fill="x", padx=24, pady=(0, 12))

        # Count label
        self._count_lbl = ctk.CTkLabel(self, text="",
                                        font=FONTS["small"],
                                        text_color=t["text_muted"],
                                        fg_color="transparent",
                                        anchor="w")
        self._count_lbl.pack(fill="x", padx=28)

        # Scrollable grid
        self._grid = ctk.CTkScrollableFrame(self,
                                             fg_color="transparent",
                                             scrollbar_button_color=t["border"],
                                             scrollbar_button_hover_color=t["accent2"])
        self._grid.pack(fill="both", expand=True, padx=20, pady=(4, 16))

        self.refresh()

    def _on_search(self, q: str):
        self._query = q
        self.refresh()

    def refresh(self):
        t = self._theme
        for w in self._grid.winfo_children():
            w.destroy()

        contacts = self._manager.search(self._query)
        self._count_lbl.configure(text=f"{len(contacts)} contact{'s' if len(contacts)!=1 else ''}")

        if not contacts:
            empty = ctk.CTkFrame(self._grid, fg_color="transparent")
            empty.pack(expand=True, pady=60)
            ctk.CTkLabel(empty, text="🔍",
                         font=("Helvetica Neue", 48),
                         fg_color="transparent",
                         text_color=t["text_muted"]).pack()
            ctk.CTkLabel(empty, text="No contacts found",
                         font=FONTS["heading"],
                         fg_color="transparent",
                         text_color=t["text_muted"]).pack(pady=8)
            return

        # Two-column grid
        left_col  = ctk.CTkFrame(self._grid, fg_color="transparent")
        right_col = ctk.CTkFrame(self._grid, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True)
        right_col.pack(side="left", fill="both", expand=True)

        for i, c in enumerate(contacts):
            col = left_col if i % 2 == 0 else right_col
            ContactCard(col, c, t,
                        on_edit=self._on_edit,
                        on_delete=self._delete,
                        on_favorite=self._toggle_fav).pack(fill="x", padx=4, pady=5)

    def _delete(self, contact):
        if messagebox.askyesno("Delete Contact",
                               f"Delete '{contact.name}'?",
                               icon="warning"):
            self._manager.delete(contact.id)

    def _toggle_fav(self, contact):
        self._manager.toggle_favorite(contact.id)


# ─── Favorites ────────────────────────────────────────────────────────────────

class FavoritesView(BaseView):
    def __init__(self, master, theme, manager, on_edit=None, **kwargs):
        super().__init__(master, theme, manager, **kwargs)
        self._on_edit = on_edit
        self._build()
        self._manager.subscribe(self.refresh)

    def _build(self):
        t = self._theme
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(24, 16))
        ctk.CTkLabel(hdr, text="★  Favorites",
                     font=FONTS["title"],
                     text_color=t["star_on"],
                     fg_color="transparent").pack(side="left")

        self._grid = ctk.CTkScrollableFrame(self,
                                             fg_color="transparent",
                                             scrollbar_button_color=t["border"])
        self._grid.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        self.refresh()

    def refresh(self):
        t = self._theme
        for w in self._grid.winfo_children():
            w.destroy()

        favs = self._manager.favorites()
        if not favs:
            ctk.CTkLabel(self._grid, text="⭐",
                         font=("Helvetica Neue", 52),
                         fg_color="transparent",
                         text_color=t["text_muted"]).pack(pady=(60, 8))
            ctk.CTkLabel(self._grid, text="No favorites yet",
                         font=FONTS["heading"],
                         fg_color="transparent",
                         text_color=t["text_muted"]).pack()
            return

        left_col  = ctk.CTkFrame(self._grid, fg_color="transparent")
        right_col = ctk.CTkFrame(self._grid, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True)
        right_col.pack(side="left", fill="both", expand=True)

        for i, c in enumerate(favs):
            col = left_col if i % 2 == 0 else right_col
            ContactCard(col, c, t,
                        on_edit=self._on_edit,
                        on_delete=self._delete,
                        on_favorite=self._toggle_fav).pack(fill="x", padx=4, pady=5)

    def _delete(self, contact):
        if messagebox.askyesno("Delete Contact", f"Delete '{contact.name}'?"):
            self._manager.delete(contact.id)

    def _toggle_fav(self, contact):
        self._manager.toggle_favorite(contact.id)


# ─── Settings ─────────────────────────────────────────────────────────────────

class SettingsView(BaseView):
    def __init__(self, master, theme, manager, on_theme_toggle=None, **kwargs):
        super().__init__(master, theme, manager, **kwargs)
        self._on_theme = on_theme_toggle
        self._dark_mode = True
        self._build()

    def _build(self):
        t = self._theme
        ctk.CTkLabel(self, text="⚙  Settings",
                     font=FONTS["title"],
                     text_color=t["text"],
                     fg_color="transparent").pack(anchor="w", padx=28, pady=(28, 20))

        container = ctk.CTkFrame(self, fg_color=t["card"],
                                  corner_radius=14,
                                  border_width=1,
                                  border_color=t["border"])
        container.pack(fill="x", padx=28, pady=8)

        def section(title):
            ctk.CTkLabel(container, text=title,
                         font=FONTS["heading"],
                         text_color=t["text_sub"],
                         fg_color="transparent").pack(anchor="w", padx=20, pady=(18, 4))
            tk.Frame(container, bg=t["border"], height=1).pack(fill="x", padx=20)

        def setting_row(icon, label, widget_fn):
            row = ctk.CTkFrame(container, fg_color="transparent", height=54)
            row.pack(fill="x", padx=20)
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"{icon}  {label}",
                         font=FONTS["body"],
                         text_color=t["text"],
                         fg_color="transparent").pack(side="left", pady=12)
            widget_fn(row)

        # Appearance
        section("Appearance")

        def theme_switch(parent):
            sw = ctk.CTkSwitch(parent, text="Dark Mode",
                                font=FONTS["small"],
                                text_color=t["text_sub"],
                                fg_color=t["border"],
                                progress_color=t["accent"],
                                button_color=t["text"],
                                command=self._toggle_theme)
            sw.pack(side="right", pady=12)
            if self._dark_mode:
                sw.select()
            self._theme_sw = sw

        setting_row("🎨", "Theme", theme_switch)

        # Export
        section("Data")

        def export_csv_btn(parent):
            ctk.CTkButton(parent, text="Export CSV",
                          width=110, height=30,
                          fg_color=t["accent2"],
                          text_color="#FFFFFF",
                          hover_color=t["accent"],
                          font=FONTS["small"],
                          corner_radius=8,
                          command=self._export_csv).pack(side="right", pady=12)

        def export_json_btn(parent):
            ctk.CTkButton(parent, text="Export JSON",
                          width=110, height=30,
                          fg_color=t["surface"],
                          text_color=t["text"],
                          hover_color=t["card_hover"],
                          font=FONTS["small"],
                          corner_radius=8,
                          command=self._export_json).pack(side="right", pady=12)

        setting_row("📄", "Export as CSV", export_csv_btn)
        setting_row("📦", "Export as JSON", export_json_btn)

        # About
        section("About")
        about = ctk.CTkFrame(container, fg_color="transparent")
        about.pack(fill="x", padx=20, pady=(12, 20))
        ctk.CTkLabel(about, text="ContactBook  v1.0",
                     font=FONTS["body"],
                     text_color=t["text"],
                     fg_color="transparent").pack(anchor="w")
        ctk.CTkLabel(about, text="Built with CustomTkinter · Python 3.10+",
                     font=FONTS["small"],
                     text_color=t["text_muted"],
                     fg_color="transparent").pack(anchor="w")

    def set_dark_mode(self, is_dark: bool):
        self._dark_mode = is_dark

    def _toggle_theme(self):
        self._dark_mode = not self._dark_mode
        if self._on_theme:
            self._on_theme(self._dark_mode)

    def _export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Export Contacts")
        if path:
            self._manager.export_csv(path)
            messagebox.showinfo("Export", f"Contacts exported to:\n{path}")

    def _export_json(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            title="Export Contacts")
        if path:
            self._manager.export_json(path)
            messagebox.showinfo("Export", f"Contacts exported to:\n{path}")
