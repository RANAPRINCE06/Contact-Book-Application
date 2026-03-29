"""
Modal dialog for adding and editing contacts.
"""
import tkinter as tk
import customtkinter as ctk
from contact import Contact, CATEGORIES
from theme import FONTS
from widgets import AvatarCanvas


class ContactModal(ctk.CTkToplevel):
    def __init__(self, master, theme, contact: Contact = None, on_save=None):
        super().__init__(master)
        self._theme = theme
        self._contact = contact
        self._on_save = on_save
        self._is_edit = contact is not None

        self.title("Edit Contact" if self._is_edit else "New Contact")
        self.geometry("460x600")
        self.resizable(False, False)
        self.configure(fg_color=theme["modal_bg"])
        self.grab_set()
        self.focus()

        # Center
        self.update_idletasks()
        px = master.winfo_rootx() + master.winfo_width()  // 2 - 230
        py = master.winfo_rooty() + master.winfo_height() // 2 - 300
        self.geometry(f"+{px}+{py}")

        self._build()
        if self._is_edit:
            self._populate()

    def _build(self):
        t = self._theme

        # Header
        hdr = ctk.CTkFrame(self, fg_color=t["surface"], corner_radius=0, height=70)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        title_txt = "✎  Edit Contact" if self._is_edit else "＋  New Contact"
        ctk.CTkLabel(hdr, text=title_txt,
                     font=FONTS["heading"],
                     text_color=t["accent"],
                     fg_color="transparent").pack(side="left", padx=24, pady=20)

        ctk.CTkButton(hdr, text="✕", width=32, height=32,
                      fg_color="transparent",
                      text_color=t["text_muted"],
                      hover_color=t["card_hover"],
                      font=("Helvetica Neue", 14),
                      command=self.destroy).pack(side="right", padx=16)

        # Avatar preview
        av_frame = ctk.CTkFrame(self, fg_color=t["modal_bg"])
        av_frame.pack(pady=(20, 0))
        self._avatar = AvatarCanvas(av_frame, size=72,
                                    bg_color="#6C63FF", initials="?",
                                    theme=t)
        self._avatar.pack()

        # Form
        form = ctk.CTkScrollableFrame(self, fg_color=t["modal_bg"],
                                      scrollbar_button_color=t["border"],
                                      scrollbar_button_hover_color=t["accent2"])
        form.pack(fill="both", expand=True, padx=24, pady=12)

        def field(label, placeholder, show=""):
            ctk.CTkLabel(form, text=label, font=FONTS["small"],
                         text_color=t["text_sub"],
                         fg_color="transparent",
                         anchor="w").pack(fill="x", pady=(8, 2))
            e = ctk.CTkEntry(form, placeholder_text=placeholder,
                             font=FONTS["body"],
                             fg_color=t["input_bg"],
                             border_color=t["border"],
                             text_color=t["text"],
                             placeholder_text_color=t["text_muted"],
                             border_width=1,
                             corner_radius=8,
                             height=40,
                             show=show)
            e.pack(fill="x")
            return e

        self._name_var  = tk.StringVar()
        self._phone_var = tk.StringVar()
        self._email_var = tk.StringVar()
        self._notes_var = tk.StringVar()

        self._name_entry  = ctk.CTkEntry(form, placeholder_text="Full Name",
                                          font=FONTS["body"],
                                          fg_color=t["input_bg"],
                                          border_color=t["accent"],
                                          text_color=t["text"],
                                          placeholder_text_color=t["text_muted"],
                                          border_width=1,
                                          corner_radius=8,
                                          height=44,
                                          textvariable=self._name_var)

        ctk.CTkLabel(form, text="Full Name", font=FONTS["small"],
                     text_color=t["text_sub"], fg_color="transparent",
                     anchor="w").pack(fill="x", pady=(4, 2))
        self._name_entry.pack(fill="x")
        self._name_var.trace_add("write", self._update_avatar)

        ctk.CTkLabel(form, text="Phone", font=FONTS["small"],
                     text_color=t["text_sub"], fg_color="transparent",
                     anchor="w").pack(fill="x", pady=(10, 2))
        self._phone_entry = ctk.CTkEntry(form, placeholder_text="+1 555-0000",
                                          font=FONTS["body"],
                                          fg_color=t["input_bg"],
                                          border_color=t["border"],
                                          text_color=t["text"],
                                          placeholder_text_color=t["text_muted"],
                                          border_width=1,
                                          corner_radius=8,
                                          height=40,
                                          textvariable=self._phone_var)
        self._phone_entry.pack(fill="x")

        ctk.CTkLabel(form, text="Email", font=FONTS["small"],
                     text_color=t["text_sub"], fg_color="transparent",
                     anchor="w").pack(fill="x", pady=(10, 2))
        self._email_entry = ctk.CTkEntry(form, placeholder_text="email@example.com",
                                          font=FONTS["body"],
                                          fg_color=t["input_bg"],
                                          border_color=t["border"],
                                          text_color=t["text"],
                                          placeholder_text_color=t["text_muted"],
                                          border_width=1,
                                          corner_radius=8,
                                          height=40,
                                          textvariable=self._email_var)
        self._email_entry.pack(fill="x")

        # Category
        ctk.CTkLabel(form, text="Category", font=FONTS["small"],
                     text_color=t["text_sub"], fg_color="transparent",
                     anchor="w").pack(fill="x", pady=(10, 2))
        self._cat_var = tk.StringVar(value="Other")
        self._cat_menu = ctk.CTkOptionMenu(form,
                                            values=list(CATEGORIES.keys()),
                                            variable=self._cat_var,
                                            font=FONTS["body"],
                                            fg_color=t["input_bg"],
                                            button_color=t["accent2"],
                                            button_hover_color=t["accent"],
                                            text_color=t["text"],
                                            dropdown_fg_color=t["card"],
                                            dropdown_text_color=t["text"],
                                            dropdown_hover_color=t["card_hover"],
                                            corner_radius=8,
                                            height=40)
        self._cat_menu.pack(fill="x")

        # Favorite
        fav_row = ctk.CTkFrame(form, fg_color="transparent")
        fav_row.pack(fill="x", pady=(10, 0))
        self._fav_var = tk.BooleanVar()
        ctk.CTkCheckBox(fav_row, text="Mark as Favorite ★",
                        variable=self._fav_var,
                        font=FONTS["body"],
                        text_color=t["text"],
                        fg_color=t["accent"],
                        hover_color=t["accent2"],
                        checkmark_color="#FFFFFF",
                        border_color=t["border"]).pack(side="left")

        # Notes
        ctk.CTkLabel(form, text="Notes", font=FONTS["small"],
                     text_color=t["text_sub"], fg_color="transparent",
                     anchor="w").pack(fill="x", pady=(10, 2))
        self._notes_text = ctk.CTkTextbox(form, height=70,
                                           font=FONTS["body"],
                                           fg_color=t["input_bg"],
                                           border_color=t["border"],
                                           text_color=t["text"],
                                           border_width=1,
                                           corner_radius=8)
        self._notes_text.pack(fill="x")

        # Buttons
        btn_row = ctk.CTkFrame(self, fg_color=t["modal_bg"])
        btn_row.pack(fill="x", padx=24, pady=16)

        ctk.CTkButton(btn_row, text="Cancel",
                      fg_color=t["surface"],
                      text_color=t["text_sub"],
                      hover_color=t["card_hover"],
                      font=FONTS["body"],
                      corner_radius=10,
                      height=42,
                      command=self.destroy).pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(btn_row, text="Save Contact",
                      fg_color=t["accent"],
                      text_color="#000000",
                      hover_color=t["accent2"],
                      font=("Helvetica Neue", 13, "bold"),
                      corner_radius=10,
                      height=42,
                      command=self._save).pack(side="left", fill="x", expand=True)

    def _update_avatar(self, *_):
        name = self._name_var.get().strip()
        if name:
            from contact import AVATAR_COLORS
            idx = sum(ord(c) for c in name) % len(AVATAR_COLORS)
            color = AVATAR_COLORS[idx]
            parts = name.split()
            if len(parts) >= 2:
                initials = (parts[0][0] + parts[-1][0]).upper()
            else:
                initials = name[:2].upper()
            self._avatar.draw(color, initials, self._theme.get("modal_bg", "#12121C"))

    def _populate(self):
        c = self._contact
        self._name_var.set(c.name)
        self._phone_var.set(c.phone)
        self._email_var.set(c.email)
        self._cat_var.set(c.category)
        self._fav_var.set(c.favorite)
        self._notes_text.insert("1.0", c.notes)
        self._update_avatar()

    def _save(self):
        name  = self._name_var.get().strip()
        phone = self._phone_var.get().strip()
        if not name or not phone:
            self._flash_error("Name and Phone are required.")
            return

        notes = self._notes_text.get("1.0", "end-1c")
        if self._is_edit:
            self._contact.name     = name
            self._contact.phone    = phone
            self._contact.email    = self._email_var.get().strip()
            self._contact.category = self._cat_var.get()
            self._contact.favorite = self._fav_var.get()
            self._contact.notes    = notes
            contact = self._contact
        else:
            contact = Contact(
                name=name,
                phone=phone,
                email=self._email_var.get().strip(),
                category=self._cat_var.get(),
                favorite=self._fav_var.get(),
                notes=notes,
            )

        if self._on_save:
            self._on_save(contact, self._is_edit)
        self.destroy()

    def _flash_error(self, msg):
        err = ctk.CTkLabel(self, text=f"⚠  {msg}",
                           text_color=self._theme["danger"],
                           fg_color=self._theme["modal_bg"],
                           font=FONTS["small"])
        err.place(relx=0.5, rely=0.96, anchor="center")
        self.after(2500, err.destroy)
