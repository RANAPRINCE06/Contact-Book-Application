"""
ContactCard: animated card widget for displaying a contact.
"""
import tkinter as tk
import customtkinter as ctk
from contact import Contact
from theme import FONTS
from widgets import AvatarCanvas


class ContactCard(ctk.CTkFrame):
    """Animated card for a single contact with hover effect."""

    def __init__(self, master, contact: Contact, theme: dict,
                 on_edit=None, on_delete=None, on_favorite=None, **kwargs):
        super().__init__(master,
                         fg_color=theme["card"],
                         corner_radius=14,
                         border_width=1,
                         border_color=theme["border"],
                         **kwargs)
        self._contact   = contact
        self._theme     = theme
        self._on_edit   = on_edit
        self._on_delete = on_delete
        self._on_fav    = on_favorite
        self._hovered   = False

        self._build()
        self._bind_hover(self)
        self._animate_in()

    def _build(self):
        t  = self._theme
        c  = self._contact

        # Accent bar top
        bar = tk.Frame(self, bg=c.category_color, height=3)
        bar.pack(fill="x")

        # Main content row
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=(10, 0))

        # Avatar
        av = AvatarCanvas(row, size=52,
                          bg_color=c.avatar_color,
                          initials=c.initials,
                          theme=t)
        av.pack(side="left", pady=4)
        self._bind_hover(av)

        # Info block
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=12)

        name_row = ctk.CTkFrame(info, fg_color="transparent")
        name_row.pack(fill="x")

        self._name_lbl = ctk.CTkLabel(name_row, text=c.name,
                                       font=FONTS["card_name"],
                                       text_color=t["text"],
                                       fg_color="transparent")
        self._name_lbl.pack(side="left")

        if c.favorite:
            ctk.CTkLabel(name_row, text=" ★",
                         font=("Helvetica Neue", 14),
                         text_color=t["star_on"],
                         fg_color="transparent").pack(side="left")

        ctk.CTkLabel(info, text=c.phone,
                     font=FONTS["small"],
                     text_color=t["text_sub"],
                     fg_color="transparent").pack(anchor="w")

        if c.email:
            ctk.CTkLabel(info, text=c.email,
                         font=FONTS["tiny"],
                         text_color=t["text_muted"],
                         fg_color="transparent").pack(anchor="w")

        # Category tag
        tag_frame = ctk.CTkFrame(row, fg_color="transparent")
        tag_frame.pack(side="right", anchor="n", pady=6)
        tag_bg = tk.Frame(tag_frame, bg=c.category_color,
                          padx=6, pady=2)
        tag_bg.pack()
        tk.Label(tag_bg, text=c.category,
                 fg=self._dark_text(c.category_color),
                 bg=c.category_color,
                 font=FONTS["tiny"]).pack()

        # Actions row
        acts = ctk.CTkFrame(self, fg_color="transparent")
        acts.pack(fill="x", padx=14, pady=(6, 10))

        def icon_btn(text, color, cmd, tip=""):
            b = ctk.CTkButton(acts, text=text, width=34, height=30,
                              fg_color="transparent",
                              text_color=t["text_muted"],
                              hover_color=t["card_hover"],
                              font=("Helvetica Neue", 14),
                              corner_radius=8,
                              command=cmd)
            b.pack(side="left", padx=2)
            b.bind("<Enter>", lambda e, bt=b, c=color: bt.configure(text_color=c))
            b.bind("<Leave>", lambda e, bt=b: bt.configure(text_color=t["text_muted"]))
            return b

        icon_btn("✎", t["accent"],  self._edit,   "Edit")
        icon_btn("★", t["star_on"], self._toggle_fav, "Favorite")
        icon_btn("✕", t["danger"],  self._delete, "Delete")

        # Notes snippet
        if c.notes:
            ctk.CTkLabel(self, text=f"📝 {c.notes[:60]}{'…' if len(c.notes)>60 else ''}",
                         font=FONTS["tiny"],
                         text_color=t["text_muted"],
                         fg_color="transparent").pack(anchor="w", padx=16, pady=(0, 8))

    def _dark_text(self, hex_color):
        """Return black or white depending on background brightness."""
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
        luminance = (0.299*r + 0.587*g + 0.114*b) / 255
        return "#000000" if luminance > 0.5 else "#FFFFFF"

    def _bind_hover(self, widget):
        widget.bind("<Enter>", self._hover_on,  add="+")
        widget.bind("<Leave>", self._hover_off, add="+")

    def _hover_on(self, _):
        self.configure(fg_color=self._theme["card_hover"],
                       border_color=self._theme["accent2"])

    def _hover_off(self, _):
        self.configure(fg_color=self._theme["card"],
                       border_color=self._theme["border"])

    def _animate_in(self):
        """Slide in from left via padding animation."""
        self._pad = 30
        self._slide_step()

    def _slide_step(self):
        if self._pad > 0:
            self._pad = max(0, self._pad - 5)
            try:
                self.pack_configure(padx=(self._pad + 4, 4))
            except Exception:
                pass
            if self._pad > 0:
                self.after(12, self._slide_step)

    def _edit(self):
        if self._on_edit:
            self._on_edit(self._contact)

    def _delete(self):
        if self._on_delete:
            self._on_delete(self._contact)

    def _toggle_fav(self):
        if self._on_fav:
            self._on_fav(self._contact)
