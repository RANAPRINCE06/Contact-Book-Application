"""
Sidebar navigation with animated active indicator.
"""
import tkinter as tk
import customtkinter as ctk
from theme import FONTS


NAV_ITEMS = [
    ("Dashboard",  "⬡"),
    ("Contacts",   "☰"),
    ("Favorites",  "★"),
    ("Settings",   "⚙"),
]


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, theme: dict, on_navigate, **kwargs):
        super().__init__(master,
                         fg_color=theme["sidebar"],
                         corner_radius=0,
                         width=200,
                         **kwargs)
        self.pack_propagate(False)
        self._theme   = theme
        self._on_nav  = on_navigate
        self._active  = "Dashboard"
        self._btns    = {}
        self._build()

    def _build(self):
        t = self._theme

        # Logo area
        logo = ctk.CTkFrame(self, fg_color="transparent", height=80)
        logo.pack(fill="x")
        logo.pack_propagate(False)

        ctk.CTkLabel(logo, text="◈",
                     font=("Helvetica Neue", 28, "bold"),
                     text_color=t["accent"],
                     fg_color="transparent").pack(side="left", padx=(20, 4), pady=20)
        ctk.CTkLabel(logo, text="Contacts",
                     font=("Helvetica Neue", 17, "bold"),
                     text_color=t["text"],
                     fg_color="transparent").pack(side="left")

        # Divider
        tk.Frame(self, bg=t["border"], height=1).pack(fill="x", padx=16, pady=4)

        # Nav items
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="x", pady=12)

        for label, icon in NAV_ITEMS:
            self._btns[label] = self._make_nav_btn(nav_frame, label, icon)

        # Spacer
        ctk.CTkFrame(self, fg_color="transparent").pack(fill="both", expand=True)

        # Bottom: add button
        tk.Frame(self, bg=t["border"], height=1).pack(fill="x", padx=16, pady=4)

        self._add_btn = ctk.CTkButton(self, text="＋  New Contact",
                                       font=("Helvetica Neue", 13, "bold"),
                                       fg_color=t["accent"],
                                       text_color="#000000",
                                       hover_color=t["accent2"],
                                       corner_radius=12,
                                       height=42)
        self._add_btn.pack(padx=16, pady=16, fill="x")

        # Version
        ctk.CTkLabel(self, text="v1.0  ·  ContactBook",
                     font=FONTS["tiny"],
                     text_color=t["text_muted"],
                     fg_color="transparent").pack(pady=(0, 12))

    def _make_nav_btn(self, parent, label, icon):
        t = self._theme
        is_active = label == self._active

        frame = ctk.CTkFrame(parent,
                              fg_color=t["nav_active"] if is_active else "transparent",
                              corner_radius=10)
        frame.pack(fill="x", padx=10, pady=3)

        # Active indicator bar
        bar = tk.Frame(frame,
                       bg=t["accent"] if is_active else t["sidebar"],
                       width=3)
        bar.pack(side="left", fill="y", padx=(4, 0))

        btn = ctk.CTkButton(frame,
                             text=f"  {icon}  {label}",
                             font=FONTS["nav"],
                             fg_color="transparent",
                             text_color=t["accent"] if is_active else t["text_sub"],
                             hover_color=t["nav_hover"],
                             anchor="w",
                             height=42,
                             corner_radius=8,
                             command=lambda l=label: self._navigate(l))
        btn.pack(fill="x", padx=4)

        btn.bind("<Enter>", lambda e: btn.configure(text_color=t["text"]) if label != self._active else None)
        btn.bind("<Leave>", lambda e: btn.configure(text_color=t["accent"] if label == self._active else t["text_sub"]))

        return frame

    def _navigate(self, label: str):
        self._on_nav(label)

    def set_active(self, label: str):
        self._active = label
        t = self._theme
        for lbl, frame in self._btns.items():
            is_act = lbl == label
            widgets = frame.winfo_children()
            bar = widgets[0] if widgets else None
            btn = widgets[1] if len(widgets) > 1 else None
            frame.configure(fg_color=t["nav_active"] if is_act else "transparent")
            if bar:
                bar.configure(bg=t["accent"] if is_act else t["sidebar"])
            if btn:
                btn.configure(text_color=t["accent"] if is_act else t["text_sub"])

    def set_add_command(self, cmd):
        self._add_btn.configure(command=cmd)

    def update_theme(self, theme: dict):
        self._theme = theme
        self.configure(fg_color=theme["sidebar"])
        # Rebuild nav with new theme
        for w in self.winfo_children():
            w.destroy()
        self._btns = {}
        self._build()
        self.set_active(self._active)
