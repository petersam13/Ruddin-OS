import tkinter as tk
from datetime import datetime
from shell import theme_engine as T

class Taskbar(tk.Frame):
    """Bottom taskbar with system controls."""

    def __init__(self, parent, on_shutdown, on_settings):
        super().__init__(
            parent,
            bg=T.c("bg_secondary"),
            bd=0, highlightthickness=1,
            highlightbackground=T.c("border"),
            height=T.sz("taskbar_h"),
        )
        self.pack_propagate(False)
        self._on_shutdown = on_shutdown
        self._on_settings = on_settings
        self._build()

    def _build(self):
        # Left: OS name
        tk.Label(
            self, text="  Rudiin OS",
            font=T.f("subhead"),
            fg=T.c("accent"), bg=T.c("bg_secondary")
        ).pack(side="left", padx=(16, 0))

        # Right: buttons
        right = tk.Frame(self, bg=T.c("bg_secondary"))
        right.pack(side="right", padx=16)

        self._make_btn(right, "⚙️", "Inställningar", self._on_settings).pack(side="left", padx=4)
        self._make_btn(right, "⏻", "Stäng av", self._on_shutdown, danger=True).pack(side="left", padx=4)

    def _make_btn(self, parent, icon, label, cmd, danger=False):
        color = T.c("danger") if danger else T.c("accent")
        hover  = T.c("danger") if danger else T.c("accent_hover")

        f = tk.Frame(parent, bg=T.c("bg_card"), bd=0,
                     highlightthickness=1, highlightbackground=T.c("border"),
                     cursor="hand2")
        lbl = tk.Label(f, text=f" {icon}  {label} ",
                       font=T.f("body"),
                       fg=color, bg=T.c("bg_card"), cursor="hand2")
        lbl.pack(padx=4, pady=4)

        def enter(_=None):
            f.config(highlightbackground=color)
            lbl.config(fg=hover)
        def leave(_=None):
            f.config(highlightbackground=T.c("border"))
            lbl.config(fg=color)

        for w in (f, lbl):
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)
            w.bind("<Button-1>", lambda _: cmd())

        return f
