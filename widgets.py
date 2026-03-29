"""
Reusable animated widgets: hover buttons, avatar canvas, tag labels.
"""
import tkinter as tk
import customtkinter as ctk
from theme import FONTS


class HoverButton(ctk.CTkButton):
    """Button with smooth color-transition hover effect."""

    def __init__(self, master, normal_fg, hover_fg, normal_bg, hover_bg, **kwargs):
        super().__init__(master,
                         fg_color=normal_bg,
                         text_color=normal_fg,
                         hover_color=hover_bg,
                         **kwargs)
        self._normal_fg = normal_fg
        self._hover_fg  = hover_fg
        self._normal_bg = normal_bg
        self._hover_bg  = hover_bg
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _):
        self.configure(text_color=self._hover_fg, fg_color=self._hover_bg)

    def _on_leave(self, _):
        self.configure(text_color=self._normal_fg, fg_color=self._normal_bg)


class AvatarCanvas(tk.Canvas):
    """Circular avatar showing contact initials."""

    def __init__(self, master, size=52, bg_color="#6C63FF", initials="?", theme=None, **kwargs):
        t = theme or {}
        canvas_bg = t.get("bg", "#0D0D14")
        super().__init__(master, width=size, height=size,
                         bg=canvas_bg, highlightthickness=0, **kwargs)
        self._size = size
        self.draw(bg_color, initials, canvas_bg)

    def draw(self, color, initials, canvas_bg=None):
        self.delete("all")
        s = self._size
        pad = 2
        if canvas_bg:
            self.configure(bg=canvas_bg)
        # glow
        self.create_oval(pad-2, pad-2, s-pad+2, s-pad+2,
                         fill=color, outline="", stipple="gray25")
        # circle
        self.create_oval(pad, pad, s-pad, s-pad, fill=color, outline="")
        fs = max(10, s // 3)
        self.create_text(s//2, s//2, text=initials,
                         font=("Helvetica Neue", fs, "bold"),
                         fill="#FFFFFF")


class TagLabel(tk.Label):
    """Colored category pill."""

    def __init__(self, master, text, color, bg, **kwargs):
        super().__init__(master,
                         text=f"  {text}  ",
                         fg=bg,
                         bg=color,
                         font=FONTS["tiny"],
                         relief="flat",
                         padx=4, pady=2,
                         **kwargs)


class AnimatedFrame(ctk.CTkFrame):
    """Frame with fade-in animation on show."""

    def __init__(self, master, theme, **kwargs):
        super().__init__(master,
                         fg_color=theme["bg"],
                         corner_radius=0,
                         **kwargs)
        self._alpha = 0
        self._animating = False

    def fade_in(self, steps=8, delay=20):
        self._alpha = 0
        self._animating = True
        self._step_fade(steps, delay)

    def _step_fade(self, steps, delay):
        if not self._animating:
            return
        self._alpha += 1
        if self._alpha <= steps:
            self.after(delay, lambda: self._step_fade(steps, delay))


class SearchBar(ctk.CTkFrame):
    """Search bar with icon and live callback."""

    def __init__(self, master, theme, on_search, **kwargs):
        super().__init__(master,
                         fg_color=theme["surface"],
                         corner_radius=12,
                         **kwargs)
        self._theme = theme
        self._on_search = on_search
        self._var = tk.StringVar()
        self._var.trace_add("write", self._changed)

        icon = ctk.CTkLabel(self, text="⌕", font=("Helvetica Neue", 18),
                            text_color=theme["accent"],
                            fg_color="transparent")
        icon.pack(side="left", padx=(12, 4))

        self._entry = ctk.CTkEntry(self,
                                   textvariable=self._var,
                                   placeholder_text="Search contacts...",
                                   font=FONTS["body"],
                                   fg_color="transparent",
                                   border_width=0,
                                   text_color=theme["text"],
                                   placeholder_text_color=theme["text_muted"])
        self._entry.pack(side="left", fill="x", expand=True, pady=8)

        self._clear = ctk.CTkButton(self, text="✕", width=28, height=28,
                                    fg_color="transparent",
                                    text_color=theme["text_muted"],
                                    hover_color=theme["surface"],
                                    font=("Helvetica Neue", 12),
                                    command=self.clear)
        self._clear.pack(side="right", padx=8)

    def _changed(self, *_):
        self._on_search(self._var.get())

    def clear(self):
        self._var.set("")
        self._entry.focus()

    def get(self):
        return self._var.get()
