import tkinter as tk
from shell import theme_engine as T

class AppButton(tk.Frame):
    """Large, touch-friendly app launcher button."""

    def __init__(self, parent, icon, label, command):
        super().__init__(
            parent,
            bg=T.c("bg_card"),
            bd=0, highlightthickness=2,
            highlightbackground=T.c("border"),
            cursor="hand2",
            width=T.sz("app_button_w"),
            height=T.sz("app_button_h"),
        )
        self.pack_propagate(False)

        self._cmd = command
        self._normal_bg = T.c("bg_card")
        self._hover_bg  = T.c("accent_soft")
        self._border_normal = T.c("border")
        self._border_hover  = T.c("accent")

        # Icon
        self.lbl_icon = tk.Label(
            self, text=icon,
            font=T.f("icon"),
            bg=self._normal_bg, fg=T.c("text_primary"),
            cursor="hand2"
        )
        self.lbl_icon.pack(pady=(18, 4))

        # Label
        self.lbl_text = tk.Label(
            self, text=label,
            font=T.f("label"),
            bg=self._normal_bg, fg=T.c("text_secondary"),
            cursor="hand2"
        )
        self.lbl_text.pack(pady=(0, 12))

        for w in (self, self.lbl_icon, self.lbl_text):
            w.bind("<Enter>",  self._on_enter)
            w.bind("<Leave>",  self._on_leave)
            w.bind("<Button-1>", self._on_click)
            w.bind("<ButtonRelease-1>", self._on_release)

    def _set_bg(self, color, border):
        self.config(bg=color, highlightbackground=border)
        self.lbl_icon.config(bg=color)
        self.lbl_text.config(bg=color)

    def _on_enter(self, _=None):
        self._set_bg(self._hover_bg, self._border_hover)

    def _on_leave(self, _=None):
        self._set_bg(self._normal_bg, self._border_normal)

    def _on_click(self, _=None):
        self.config(bg=T.c("accent_soft"))
        self.lbl_icon.config(bg=T.c("accent_soft"))
        self.lbl_text.config(bg=T.c("accent_soft"))

    def _on_release(self, _=None):
        self._on_enter()
        self._cmd()
